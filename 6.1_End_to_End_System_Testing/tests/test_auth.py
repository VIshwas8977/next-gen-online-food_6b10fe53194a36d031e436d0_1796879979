import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import create_app
from app.auth import role_required
from app.routes import users as users_route


class FakeUsersTable:
    def __init__(self):
        self.items = {}

    def put_item(self, Item, **_kwargs):
        self.items[Item["user_id"]] = dict(Item)
        return {}

    def get_item(self, Key):
        item = self.items.get(Key["user_id"])
        return {"Item": dict(item)} if item else {}

    def query(self, IndexName=None, KeyConditionExpression=None, Limit=None):
        val = KeyConditionExpression.get_expression()["values"][1]
        matches = [dict(u) for u in self.items.values() if u.get("email") == val]
        return {"Items": matches[:Limit] if Limit else matches}

    def update_item(self, Key, UpdateExpression, ExpressionAttributeValues, ExpressionAttributeNames=None, **_kwargs):
        item = self.items[Key["user_id"]]
        item["name"] = ExpressionAttributeValues[":name"]
        item["phone"] = ExpressionAttributeValues[":phone"]
        item["address"] = ExpressionAttributeValues[":address"]
        return {"Attributes": dict(item)}


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setattr(users_route, "users_table", FakeUsersTable())
    app = create_app({"TESTING": True})

    @app.route("/api/test/restaurant")
    @role_required(["restaurant"])
    def restaurant_only():
        return {"ok": True}, 200

    return app.test_client()


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


def test_auth_and_roles(client):
    reg = client.post(
        "/api/auth/register",
        json={"name": "Varshitha", "email": "v@example.com", "password": "password123", "role": "customer"},
    )
    assert reg.status_code == 201
    token = reg.get_json()["token"]

    login = client.post(
        "/api/auth/login",
        json={"email": "v@example.com", "password": "password123"},
    )
    assert login.status_code == 200

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.get_json()["user"]["email"] == "v@example.com"

    forbidden = client.get("/api/test/restaurant", headers={"Authorization": f"Bearer {token}"})
    assert forbidden.status_code == 403
