from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import current_app, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from app.config import Config

VALID_ROLES = {"customer", "restaurant", "delivery"}


def hash_password(password):
    return generate_password_hash(password)


def verify_password(password, password_hash):
    return check_password_hash(password_hash, password)


def generate_token(user):
    secret = current_app.config.get("JWT_SECRET", Config.JWT_SECRET) if current_app else Config.JWT_SECRET
    now = datetime.now(timezone.utc)
    payload = {
        "user_id": user["user_id"],
        "email": user["email"],
        "name": user.get("name", ""),
        "role": user["role"],
        "iat": now,
        "exp": now + timedelta(hours=Config.JWT_EXPIRY_HOURS),
    }
    return jwt.encode(payload, secret, algorithm="HS256")


def decode_token(token):
    secret = current_app.config.get("JWT_SECRET", Config.JWT_SECRET) if current_app else Config.JWT_SECRET
    return jwt.decode(token, secret, algorithms=["HS256"])


def role_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            token = auth_header.replace("Bearer ", "").strip()
            if not token:
                return jsonify({"error": "Missing token"}), 401
            try:
                payload = decode_token(token)
                if payload.get("role") not in allowed_roles:
                    return jsonify({"error": "Access forbidden for your role"}), 403
                request.user = payload
            except jwt.ExpiredSignatureError:
                return jsonify({"error": "Token expired"}), 401
            except jwt.InvalidTokenError:
                return jsonify({"error": "Invalid token"}), 401
            return f(*args, **kwargs)

        return wrapper

    return decorator
