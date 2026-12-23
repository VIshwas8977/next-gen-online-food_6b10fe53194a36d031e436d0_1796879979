from datetime import datetime, timezone
from decimal import Decimal
import uuid

from boto3.dynamodb.conditions import Attr, Key
from botocore.exceptions import ClientError
from flask import Blueprint, current_app, jsonify, request

from app.auth import role_required
from app.aws_clients import deliveries_table, orders_table, restaurants_table
from app.sns_helper import notify_order_placed, notify_order_status

orders_bp = Blueprint("orders", __name__)

ALLOWED_STATUS_BY_ROLE = {
    "restaurant": {"PREPARING"},
    "delivery": {"PICKED_UP", "DELIVERED"},
}

VALID_TRANSITIONS = {
    "PLACED": {"PREPARING"},
    "PREPARING": {"PICKED_UP"},
    "PICKED_UP": {"DELIVERED"},
    "DELIVERED": set(),
}


def _to_number(val):
    if isinstance(val, Decimal):
        return float(val)
    return float(val) if val is not None else 0.0


def _serialize_order(order):
    items = []
    for entry in order.get("items", []):
        items.append({
            "item_id": entry.get("item_id", ""),
            "name": entry.get("name", ""),
            "price": _to_number(entry.get("price", 0)),
            "quantity": int(entry.get("quantity", 1)),
        })

    return {
        "order_id": order["order_id"],
        "customer_id": order.get("customer_id", ""),
        "customer_name": order.get("customer_name", ""),
        "restaurant_id": order.get("restaurant_id", ""),
        "restaurant_name": order.get("restaurant_name", ""),
        "rider_id": order.get("rider_id", ""),
        "delivery_address": order.get("delivery_address", ""),
        "items": items,
        "total": _to_number(order.get("total", 0)),
        "status": order.get("status", "PLACED"),
        "timestamp": order.get("timestamp", ""),
    }


def _query_orders_gsi(index_name, attr_name, attr_value):
    try:
        res = orders_table.query(
            IndexName=index_name,
            KeyConditionExpression=Key(attr_name).eq(attr_value),
            ScanIndexForward=False,
        )
        return res.get("Items", [])
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "ValidationException":
            raise
        items = orders_table.scan(
            FilterExpression=Attr(attr_name).eq(attr_value)
        ).get("Items", [])
        items.sort(key=lambda o: o.get("timestamp", ""), reverse=True)
        return items


def _find_delivery_by_order(order_id):
    try:
        res = deliveries_table.query(
            IndexName="order-delivery-index",
            KeyConditionExpression=Key("order_id").eq(order_id),
            Limit=1,
        )
        items = res.get("Items", [])
        return items[0] if items else None
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "ValidationException":
            raise
        items = deliveries_table.scan(
            FilterExpression=Attr("order_id").eq(order_id),
            Limit=1,
        ).get("Items", [])
        return items[0] if items else None


@orders_bp.route("/api/orders", methods=["POST"])
@role_required(["customer"])
def place_order():
    data = request.get_json() or {}
    restaurant_id = (data.get("restaurant_id") or "").strip()
    delivery_address = (data.get("delivery_address") or "").strip()
    raw_items = data.get("items") or []

    if not restaurant_id or not raw_items:
        return jsonify({"error": "restaurant_id and items are required"}), 400
    if not delivery_address:
        return jsonify({"error": "delivery_address is required"}), 400

    restaurant = restaurants_table.get_item(
        Key={"restaurant_id": restaurant_id}
    ).get("Item")
    if not restaurant:
        return jsonify({"error": "Restaurant not found"}), 404

    cleaned_items = []
    computed_total = Decimal("0.00")
    for entry in raw_items:
        qty = int(entry.get("quantity", 1))
        price = Decimal(str(entry.get("price", 0)))
        if qty <= 0 or price < 0:
            return jsonify({"error": "Invalid item quantity or price"}), 400
        cleaned_items.append({
            "item_id": str(entry.get("item_id", "")),
            "name": str(entry.get("name", "")),
            "price": price,
            "quantity": qty,
        })
        computed_total += price * qty

    order_id = str(uuid.uuid4())
    order_item = {
        "order_id": order_id,
        "customer_id": request.user["user_id"],
        "customer_name": request.user.get("name", ""),
        "restaurant_id": restaurant_id,
        "restaurant_name": restaurant.get("name", ""),
        "delivery_address": delivery_address,
        "items": cleaned_items,
        "total": computed_total,
        "status": "PLACED",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    orders_table.put_item(Item=order_item)

    topic_arn = current_app.config.get("SNS_TOPIC_ARN") or None
    notify_order_placed(order_item, topic_arn=topic_arn)

    return jsonify({"message": "Order placed", "order": _serialize_order(order_item)}), 201


@orders_bp.route("/api/orders", methods=["GET"])
@role_required(["customer", "restaurant", "delivery"])
def list_orders():
    role = request.user["role"]
    user_id = request.user["user_id"]

    if role == "customer":
        orders = _query_orders_gsi("customer-orders-index", "customer_id", user_id)
        return jsonify({"orders": [_serialize_order(o) for o in orders]}), 200

    if role == "restaurant":
        requested_rest = (request.args.get("restaurant_id") or "").strip()
        try:
            owned = restaurants_table.query(
                IndexName="owner-index",
                KeyConditionExpression=Key("owner_id").eq(user_id),
            ).get("Items", [])
        except ClientError as exc:
            if exc.response["Error"]["Code"] != "ValidationException":
                raise
            owned = restaurants_table.scan(
                FilterExpression=Attr("owner_id").eq(user_id)
            ).get("Items", [])

        owned_ids = [r["restaurant_id"] for r in owned]
        if requested_rest:
            if requested_rest not in owned_ids:
                return jsonify({"error": "Access forbidden for this restaurant"}), 403
            target_ids = [requested_rest]
        else:
            target_ids = owned_ids

        all_orders = []
        for rid in target_ids:
            all_orders.extend(_query_orders_gsi("restaurant-orders-index", "restaurant_id", rid))
        all_orders.sort(key=lambda o: o.get("timestamp", ""), reverse=True)
        return jsonify({"orders": [_serialize_order(o) for o in all_orders]}), 200

    ready_orders = _query_orders_gsi("status-orders-index", "status", "PREPARING")
    my_orders = _query_orders_gsi("rider-orders-index", "rider_id", user_id)

    merged = {o["order_id"]: o for o in ready_orders}
    for o in my_orders:
        merged[o["order_id"]] = o

    ordered_list = sorted(merged.values(), key=lambda o: o.get("timestamp", ""), reverse=True)
    return jsonify({"orders": [_serialize_order(o) for o in ordered_list]}), 200


@orders_bp.route("/api/deliveries", methods=["GET"])
@role_required(["delivery"])
def list_deliveries():
    user_id = request.user["user_id"]
    try:
        items = deliveries_table.query(
            IndexName="rider-deliveries-index",
            KeyConditionExpression=Key("rider_id").eq(user_id),
        ).get("Items", [])
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "ValidationException":
            raise
        items = deliveries_table.scan(
            FilterExpression=Attr("rider_id").eq(user_id)
        ).get("Items", [])
    return jsonify({"deliveries": items}), 200


@orders_bp.route("/api/orders/<order_id>/status", methods=["PATCH"])
@role_required(["restaurant", "delivery"])
def update_order_status(order_id):
    data = request.get_json() or {}
    new_status = (data.get("status") or "").strip().upper()
    role = request.user["role"]

    if new_status not in ALLOWED_STATUS_BY_ROLE.get(role, set()):
        return jsonify({"error": f"Role '{role}' cannot set status to '{new_status}'"}), 403

    order = orders_table.get_item(Key={"order_id": order_id}).get("Item")
    if not order:
        return jsonify({"error": "Order not found"}), 404

    current_status = order.get("status", "PLACED")
    if new_status not in VALID_TRANSITIONS.get(current_status, set()):
        return jsonify({"error": f"Cannot move order from {current_status} to {new_status}"}), 400

    if role == "restaurant":
        restaurant = restaurants_table.get_item(
            Key={"restaurant_id": order.get("restaurant_id", "")}
        ).get("Item")
        if not restaurant or restaurant.get("owner_id") != request.user["user_id"]:
            return jsonify({"error": "You do not own this restaurant"}), 403

    update_expr = "SET #s = :status"
    expr_names = {"#s": "status"}
    expr_values = {":status": new_status}
    rider_id = order.get("rider_id")
    now = datetime.now(timezone.utc).isoformat()

    if role == "delivery" and new_status == "PICKED_UP":
        rider_id = request.user["user_id"]
        update_expr += ", rider_id = :rider"
        expr_values[":rider"] = rider_id
    elif role == "delivery" and new_status == "DELIVERED":
        if order.get("rider_id") and order.get("rider_id") != request.user["user_id"]:
            return jsonify({"error": "Order is assigned to another delivery partner"}), 403

    updated = orders_table.update_item(
        Key={"order_id": order_id},
        UpdateExpression=update_expr,
        ExpressionAttributeNames=expr_names,
        ExpressionAttributeValues=expr_values,
        ReturnValues="ALL_NEW",
    )["Attributes"]

    if role == "delivery" and new_status == "PICKED_UP":
        deliveries_table.put_item(
            Item={
                "delivery_id": str(uuid.uuid4()),
                "order_id": order_id,
                "rider_id": rider_id,
                "restaurant_id": order.get("restaurant_id", ""),
                "delivery_address": order.get("delivery_address", ""),
                "status": "PICKED_UP",
                "picked_up_at": now,
            }
        )
    elif role == "delivery" and new_status == "DELIVERED":
        delivery = _find_delivery_by_order(order_id)
        if delivery:
            deliveries_table.update_item(
                Key={"delivery_id": delivery["delivery_id"]},
                UpdateExpression="SET #s = :status, delivered_at = :ts",
                ExpressionAttributeNames={"#s": "status"},
                ExpressionAttributeValues={":status": "DELIVERED", ":ts": now},
            )

    topic_arn = current_app.config.get("SNS_TOPIC_ARN") or None
    notify_order_status(order_id, new_status, rider_id=rider_id, topic_arn=topic_arn)

    return jsonify({"message": f"Order updated to {new_status}", "order": _serialize_order(updated)}), 200
