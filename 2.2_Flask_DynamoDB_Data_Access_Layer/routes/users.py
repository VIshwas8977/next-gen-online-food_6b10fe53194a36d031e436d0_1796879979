from datetime import datetime, timezone
import uuid

from boto3.dynamodb.conditions import Attr, Key
from botocore.exceptions import ClientError
from flask import Blueprint, jsonify, request

from app.auth import VALID_ROLES, generate_token, hash_password, role_required, verify_password
from app.aws_clients import users_table

users_bp = Blueprint("users", __name__)


def _user_response(user):
    return {
        "user_id": user["user_id"],
        "name": user.get("name", ""),
        "email": user["email"],
        "role": user["role"],
        "phone": user.get("phone", ""),
        "address": user.get("address", ""),
    }


def _find_by_email(email):
    try:
        res = users_table.query(
            IndexName="email-index",
            KeyConditionExpression=Key("email").eq(email),
            Limit=1,
        )
        items = res.get("Items", [])
        return items[0] if items else None
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "ValidationException":
            raise
        res = users_table.scan(FilterExpression=Attr("email").eq(email), Limit=1)
        items = res.get("Items", [])
        return items[0] if items else None


@users_bp.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    phone = (data.get("phone") or "").strip()
    address = (data.get("address") or "").strip()
    role = (data.get("role") or "customer").strip().lower()

    if not name or not email or not password:
        return jsonify({"error": "Name, email, and password are required"}), 400
    if "@" not in email:
        return jsonify({"error": "Invalid email"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    if role not in VALID_ROLES:
        return jsonify({"error": "Invalid role"}), 400

    if _find_by_email(email):
        return jsonify({"error": "Email already registered"}), 409

    user_item = {
        "user_id": str(uuid.uuid4()),
        "name": name,
        "email": email,
        "password_hash": hash_password(password),
        "role": role,
        "phone": phone,
        "address": address,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    users_table.put_item(Item=user_item)

    token = generate_token(user_item)
    return jsonify({"token": token, "user": _user_response(user_item)}), 201


@users_bp.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = _find_by_email(email)
    if not user or not verify_password(password, user.get("password_hash", "")):
        return jsonify({"error": "Invalid email or password"}), 401

    token = generate_token(user)
    return jsonify({"token": token, "user": _user_response(user)}), 200


@users_bp.route("/api/auth/me", methods=["GET"])
@role_required(["customer", "restaurant", "delivery"])
def get_me():
    user = users_table.get_item(Key={"user_id": request.user["user_id"]}).get("Item")
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"user": _user_response(user)}), 200


@users_bp.route("/api/auth/me", methods=["PATCH"])
@role_required(["customer", "restaurant", "delivery"])
def update_me():
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    phone = (data.get("phone") or "").strip()
    address = (data.get("address") or "").strip()

    result = users_table.update_item(
        Key={"user_id": request.user["user_id"]},
        UpdateExpression="SET #n = :name, phone = :phone, address = :address",
        ExpressionAttributeNames={"#n": "name"},
        ExpressionAttributeValues={":name": name, ":phone": phone, ":address": address},
        ReturnValues="ALL_NEW",
    )
    return jsonify({"user": _user_response(result["Attributes"])}), 200
