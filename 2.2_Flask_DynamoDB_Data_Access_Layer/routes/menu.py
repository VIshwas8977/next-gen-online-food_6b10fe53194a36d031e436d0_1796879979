from datetime import datetime, timezone
from decimal import Decimal
import uuid

from boto3.dynamodb.conditions import Attr, Key
from botocore.exceptions import ClientError
from flask import Blueprint, jsonify, request

from app.auth import role_required
from app.aws_clients import menu_table, restaurants_table

menu_bp = Blueprint("menu", __name__)


def _to_float(val):
    if isinstance(val, Decimal):
        return float(val)
    return float(val) if val is not None else 0.0


def _serialize_item(item):
    return {
        "restaurant_id": item["restaurant_id"],
        "item_id": item["item_id"],
        "name": item.get("name", ""),
        "price": _to_float(item.get("price", 0)),
        "category": item.get("category", "General"),
        "available": bool(item.get("available", True)),
    }


def _get_restaurant(restaurant_id):
    return restaurants_table.get_item(Key={"restaurant_id": restaurant_id}).get("Item")


@menu_bp.route("/api/restaurants", methods=["GET"])
def list_restaurants():
    items = restaurants_table.scan().get("Items", [])
    items.sort(key=lambda r: r.get("name", "").lower())
    return jsonify({"restaurants": items}), 200


@menu_bp.route("/api/restaurants/mine", methods=["GET"])
@role_required(["restaurant"])
def list_my_restaurants():
    owner_id = request.user["user_id"]
    try:
        res = restaurants_table.query(
            IndexName="owner-index",
            KeyConditionExpression=Key("owner_id").eq(owner_id),
        )
        items = res.get("Items", [])
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "ValidationException":
            raise
        items = restaurants_table.scan(
            FilterExpression=Attr("owner_id").eq(owner_id)
        ).get("Items", [])
    return jsonify({"restaurants": items}), 200


@menu_bp.route("/api/restaurants", methods=["POST"])
@role_required(["restaurant"])
def create_restaurant():
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    address = (data.get("address") or "").strip()
    cuisine = (data.get("cuisine") or "").strip()

    if not name or not address:
        return jsonify({"error": "Name and address are required"}), 400

    restaurant = {
        "restaurant_id": str(uuid.uuid4()),
        "owner_id": request.user["user_id"],
        "name": name,
        "address": address,
        "cuisine": cuisine,
        "is_open": bool(data.get("is_open", True)),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    restaurants_table.put_item(Item=restaurant)
    return jsonify({"restaurant": restaurant}), 201


@menu_bp.route("/api/restaurants/<restaurant_id>", methods=["PATCH"])
@role_required(["restaurant"])
def update_restaurant(restaurant_id):
    restaurant = _get_restaurant(restaurant_id)
    if not restaurant:
        return jsonify({"error": "Restaurant not found"}), 404
    if restaurant.get("owner_id") != request.user["user_id"]:
        return jsonify({"error": "You do not own this restaurant"}), 403

    data = request.get_json() or {}
    is_open = data.get("is_open")
    name = data.get("name")
    address = data.get("address")

    updates = []
    names = {}
    values = {}

    if name is not None and name.strip():
        updates.append("#n = :name")
        names["#n"] = "name"
        values[":name"] = name.strip()
    if address is not None and address.strip():
        updates.append("address = :address")
        values[":address"] = address.strip()
    if is_open is not None:
        updates.append("is_open = :open")
        values[":open"] = bool(is_open)

    if not updates:
        return jsonify({"error": "No valid fields to update"}), 400

    kwargs = {
        "Key": {"restaurant_id": restaurant_id},
        "UpdateExpression": "SET " + ", ".join(updates),
        "ExpressionAttributeValues": values,
        "ReturnValues": "ALL_NEW",
    }
    if names:
        kwargs["ExpressionAttributeNames"] = names

    updated = restaurants_table.update_item(**kwargs)["Attributes"]
    return jsonify({"restaurant": updated}), 200


@menu_bp.route("/api/restaurants/<restaurant_id>/menu", methods=["GET"])
def get_menu(restaurant_id):
    restaurant = _get_restaurant(restaurant_id)
    if not restaurant:
        return jsonify({"error": "Restaurant not found"}), 404

    res = menu_table.query(
        KeyConditionExpression=Key("restaurant_id").eq(restaurant_id)
    )
    items = [_serialize_item(item) for item in res.get("Items", [])]
    return jsonify({"restaurant": restaurant, "items": items}), 200


@menu_bp.route("/api/restaurants/<restaurant_id>/menu", methods=["POST"])
@role_required(["restaurant"])
def add_menu_item(restaurant_id):
    restaurant = _get_restaurant(restaurant_id)
    if not restaurant:
        return jsonify({"error": "Restaurant not found"}), 404
    if restaurant.get("owner_id") != request.user["user_id"]:
        return jsonify({"error": "You do not own this restaurant"}), 403

    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    category = (data.get("category") or "Main Course").strip()
    price = data.get("price")

    if not name or price is None:
        return jsonify({"error": "Name and price are required"}), 400

    try:
        decimal_price = Decimal(str(price))
        if decimal_price <= 0:
            raise ValueError()
    except Exception:
        return jsonify({"error": "Price must be a positive number"}), 400

    item = {
        "restaurant_id": restaurant_id,
        "item_id": str(uuid.uuid4()),
        "name": name,
        "price": decimal_price,
        "category": category,
        "available": bool(data.get("available", True)),
    }
    menu_table.put_item(Item=item)
    return jsonify({"item": _serialize_item(item)}), 201


@menu_bp.route("/api/restaurants/<restaurant_id>/menu/<item_id>", methods=["PATCH"])
@role_required(["restaurant"])
def update_menu_item(restaurant_id, item_id):
    restaurant = _get_restaurant(restaurant_id)
    if not restaurant:
        return jsonify({"error": "Restaurant not found"}), 404
    if restaurant.get("owner_id") != request.user["user_id"]:
        return jsonify({"error": "You do not own this restaurant"}), 403

    existing = menu_table.get_item(
        Key={"restaurant_id": restaurant_id, "item_id": item_id}
    ).get("Item")
    if not existing:
        return jsonify({"error": "Menu item not found"}), 404

    data = request.get_json() or {}
    updates = []
    names = {}
    values = {}

    if "name" in data and (data["name"] or "").strip():
        updates.append("#n = :name")
        names["#n"] = "name"
        values[":name"] = data["name"].strip()
    if "category" in data and (data["category"] or "").strip():
        updates.append("category = :cat")
        values[":cat"] = data["category"].strip()
    if "price" in data and data["price"] is not None:
        try:
            decimal_price = Decimal(str(data["price"]))
            if decimal_price <= 0:
                raise ValueError()
        except Exception:
            return jsonify({"error": "Price must be a positive number"}), 400
        updates.append("price = :price")
        values[":price"] = decimal_price
    if "available" in data:
        updates.append("available = :avail")
        values[":avail"] = bool(data["available"])

    if not updates:
        return jsonify({"error": "No valid fields to update"}), 400

    kwargs = {
        "Key": {"restaurant_id": restaurant_id, "item_id": item_id},
        "UpdateExpression": "SET " + ", ".join(updates),
        "ExpressionAttributeValues": values,
        "ReturnValues": "ALL_NEW",
    }
    if names:
        kwargs["ExpressionAttributeNames"] = names

    updated = menu_table.update_item(**kwargs)["Attributes"]
    return jsonify({"item": _serialize_item(updated)}), 200


@menu_bp.route("/api/restaurants/<restaurant_id>/menu/<item_id>", methods=["DELETE"])
@role_required(["restaurant"])
def delete_menu_item(restaurant_id, item_id):
    restaurant = _get_restaurant(restaurant_id)
    if not restaurant:
        return jsonify({"error": "Restaurant not found"}), 404
    if restaurant.get("owner_id") != request.user["user_id"]:
        return jsonify({"error": "You do not own this restaurant"}), 403

    menu_table.delete_item(Key={"restaurant_id": restaurant_id, "item_id": item_id})
    return jsonify({"message": "Menu item deleted"}), 200
