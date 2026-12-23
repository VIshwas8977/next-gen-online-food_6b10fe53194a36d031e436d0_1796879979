import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import create_app
from app.routes import menu as menu_route
from app.routes import orders as orders_route
from app.routes import users as users_route


class FakeTable:
    def __init__(self, key_fields):
        self.key_fields = key_fields
        self.rows = {}

    def _key(self, item):
        return tuple(item[k] for k in self.key_fields)

    def put_item(self, Item, **_kwargs):
        self.rows[self._key(Item)] = dict(Item)
        return {}

    def get_item(self, Key):
        k = tuple(Key[f] for f in self.key_fields)
        row = self.rows.get(k)
        return {"Item": dict(row)} if row else {}

    def delete_item(self, Key):
        k = tuple(Key[f] for f in self.key_fields)
        self.rows.pop(k, None)
        return {}

    def scan(self, FilterExpression=None, Limit=None):
        items = [dict(r) for r in self.rows.values()]
        if FilterExpression is not None:
            expr = FilterExpression.get_expression()
            attr_name = expr["values"][0].name
            target = expr["values"][1]
            items = [i for i in items if i.get(attr_name) == target]
        return {"Items": items[:Limit] if Limit else items}

    def query(self, IndexName=None, KeyConditionExpression=None, Limit=None, **_kwargs):
        expr = KeyConditionExpression.get_expression()
        attr_name = expr["values"][0].name
        target = expr["values"][1]
        matches = [dict(r) for r in self.rows.values() if r.get(attr_name) == target]
        return {"Items": matches[:Limit] if Limit else matches}

    def update_item(self, Key, UpdateExpression, ExpressionAttributeValues, ExpressionAttributeNames=None, **_kwargs):
        k = tuple(Key[f] for f in self.key_fields)
        item = self.rows[k]
        if ":name" in ExpressionAttributeValues:
            item["name"] = ExpressionAttributeValues[":name"]
        if ":address" in ExpressionAttributeValues:
            item["address"] = ExpressionAttributeValues[":address"]
        if ":open" in ExpressionAttributeValues:
            item["is_open"] = ExpressionAttributeValues[":open"]
        if ":cat" in ExpressionAttributeValues:
            item["category"] = ExpressionAttributeValues[":cat"]
        if ":price" in ExpressionAttributeValues:
            item["price"] = ExpressionAttributeValues[":price"]
        if ":avail" in ExpressionAttributeValues:
            item["available"] = ExpressionAttributeValues[":avail"]
        if ":status" in ExpressionAttributeValues:
            item["status"] = ExpressionAttributeValues[":status"]
        if ":rider" in ExpressionAttributeValues:
            item["rider_id"] = ExpressionAttributeValues[":rider"]
        if ":ts" in ExpressionAttributeValues:
            item["delivered_at"] = ExpressionAttributeValues[":ts"]
        return {"Attributes": dict(item)}


@pytest.fixture()
def env(monkeypatch):
    users_tbl = FakeTable(["user_id"])
    restaurants_tbl = FakeTable(["restaurant_id"])
    menu_tbl = FakeTable(["restaurant_id", "item_id"])
    orders_tbl = FakeTable(["order_id"])
    deliveries_tbl = FakeTable(["delivery_id"])

    sns_messages = []

    monkeypatch.setattr(users_route, "users_table", users_tbl)
    monkeypatch.setattr(menu_route, "restaurants_table", restaurants_tbl)
    monkeypatch.setattr(menu_route, "menu_table", menu_tbl)
    monkeypatch.setattr(orders_route, "orders_table", orders_tbl)
    monkeypatch.setattr(orders_route, "restaurants_table", restaurants_tbl)
    monkeypatch.setattr(orders_route, "deliveries_table", deliveries_tbl)
    monkeypatch.setattr(
        orders_route,
        "notify_order_placed",
        lambda order, topic_arn=None: sns_messages.append(("PLACED", order["order_id"])),
    )
    monkeypatch.setattr(
        orders_route,
        "notify_order_status",
        lambda order_id, status, rider_id=None, topic_arn=None: sns_messages.append((status, order_id)),
    )

    app = create_app({"TESTING": True})
    return app.test_client(), sns_messages


def test_menu_and_order_lifecycle(env):
    client, sns_messages = env

    owner = client.post(
        "/api/auth/register",
        json={"name": "Owner", "email": "owner@example.com", "password": "password123", "role": "restaurant"},
    ).get_json()
    owner_hdr = {"Authorization": f"Bearer {owner['token']}"}

    customer = client.post(
        "/api/auth/register",
        json={"name": "Cust", "email": "cust@example.com", "password": "password123", "role": "customer"},
    ).get_json()
    cust_hdr = {"Authorization": f"Bearer {customer['token']}"}

    rider = client.post(
        "/api/auth/register",
        json={"name": "Rider", "email": "rider@example.com", "password": "password123", "role": "delivery"},
    ).get_json()
    rider_hdr = {"Authorization": f"Bearer {rider['token']}"}

    rest_res = client.post(
        "/api/restaurants",
        headers=owner_hdr,
        json={"name": "Spice Hub", "address": "Banjara Hills", "cuisine": "Indian"},
    )
    assert rest_res.status_code == 201
    rest_id = rest_res.get_json()["restaurant"]["restaurant_id"]

    item_res = client.post(
        f"/api/restaurants/{rest_id}/menu",
        headers=owner_hdr,
        json={"name": "Paneer Tikka", "price": 220, "category": "Starters"},
    )
    assert item_res.status_code == 201
    item_id = item_res.get_json()["item"]["item_id"]

    menu_res = client.get(f"/api/restaurants/{rest_id}/menu")
    assert menu_res.status_code == 200
    assert len(menu_res.get_json()["items"]) == 1

    upd_item = client.patch(
        f"/api/restaurants/{rest_id}/menu/{item_id}",
        headers=owner_hdr,
        json={"available": False},
    )
    assert upd_item.status_code == 200
    assert upd_item.get_json()["item"]["available"] is False

    order_res = client.post(
        "/api/orders",
        headers=cust_hdr,
        json={
            "restaurant_id": rest_id,
            "delivery_address": "12 MG Road",
            "items": [{"item_id": item_id, "name": "Paneer Tikka", "price": 220, "quantity": 2}],
        },
    )
    assert order_res.status_code == 201
    order = order_res.get_json()["order"]
    assert order["total"] == 440.0
    assert order["status"] == "PLACED"
    order_id = order["order_id"]

    # Customer cannot change order status
    assert client.patch(
        f"/api/orders/{order_id}/status",
        headers=cust_hdr,
        json={"status": "PREPARING"},
    ).status_code == 403

    # Restaurant marks PREPARING
    prep = client.patch(
        f"/api/orders/{order_id}/status",
        headers=owner_hdr,
        json={"status": "PREPARING"},
    )
    assert prep.status_code == 200
    assert prep.get_json()["order"]["status"] == "PREPARING"

    # Delivery rider sees PREPARING order, picks it up, and delivers it
    rider_orders = client.get("/api/orders", headers=rider_hdr).get_json()["orders"]
    assert len(rider_orders) == 1

    picked = client.patch(
        f"/api/orders/{order_id}/status",
        headers=rider_hdr,
        json={"status": "PICKED_UP"},
    )
    assert picked.status_code == 200
    assert picked.get_json()["order"]["rider_id"] == rider["user"]["user_id"]

    delivered = client.patch(
        f"/api/orders/{order_id}/status",
        headers=rider_hdr,
        json={"status": "DELIVERED"},
    )
    assert delivered.status_code == 200
    assert delivered.get_json()["order"]["status"] == "DELIVERED"

    deliveries = client.get("/api/deliveries", headers=rider_hdr).get_json()["deliveries"]
    assert len(deliveries) == 1
    assert deliveries[0]["status"] == "DELIVERED"

    assert [m[0] for m in sns_messages] == ["PLACED", "PREPARING", "PICKED_UP", "DELIVERED"]
