import argparse
import json
import sys
import urllib.error
import urllib.request
import uuid


def request_json(base_url, method, path, body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(f"{base_url}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8"))


def run_smoke_test(base_url):
    status, health = request_json(base_url, "GET", "/api/health")
    assert status == 200 and health.get("status") == "ok", f"Health failed: {status} {health}"

    tag = uuid.uuid4().hex[:8]
    _, owner = request_json(
        base_url,
        "POST",
        "/api/auth/register",
        {"name": "E2E Owner", "email": f"owner-{tag}@example.com", "password": "password123", "role": "restaurant"},
    )
    _, cust = request_json(
        base_url,
        "POST",
        "/api/auth/register",
        {"name": "E2E Cust", "email": f"cust-{tag}@example.com", "password": "password123", "role": "customer"},
    )
    _, rider = request_json(
        base_url,
        "POST",
        "/api/auth/register",
        {"name": "E2E Rider", "email": f"rider-{tag}@example.com", "password": "password123", "role": "delivery"},
    )

    owner_token = owner["token"]
    cust_token = cust["token"]
    rider_token = rider["token"]

    st, rest = request_json(
        base_url,
        "POST",
        "/api/restaurants",
        {"name": f"E2E Kitchen {tag}", "address": "Hyderabad", "cuisine": "Indian"},
        token=owner_token,
    )
    assert st == 201, rest
    rest_id = rest["restaurant"]["restaurant_id"]

    st, item = request_json(
        base_url,
        "POST",
        f"/api/restaurants/{rest_id}/menu",
        {"name": "Veg Biryani", "price": 199, "category": "Main"},
        token=owner_token,
    )
    assert st == 201, item
    dish = item["item"]

    st, order_res = request_json(
        base_url,
        "POST",
        "/api/orders",
        {
            "restaurant_id": rest_id,
            "delivery_address": "Test Street, Hyderabad",
            "items": [{"item_id": dish["item_id"], "name": dish["name"], "price": dish["price"], "quantity": 1}],
        },
        token=cust_token,
    )
    assert st == 201, order_res
    order_id = order_res["order"]["order_id"]

    for role_token, next_status in [
        (owner_token, "PREPARING"),
        (rider_token, "PICKED_UP"),
        (rider_token, "DELIVERED"),
    ]:
        st, upd = request_json(
            base_url,
            "PATCH",
            f"/api/orders/{order_id}/status",
            {"status": next_status},
            token=role_token,
        )
        assert st == 200 and upd["order"]["status"] == next_status, upd

    st, deliv = request_json(base_url, "GET", "/api/deliveries", token=rider_token)
    assert st == 200 and any(d.get("order_id") == order_id and d.get("status") == "DELIVERED" for d in deliv.get("deliveries", [])), deliv

    print(f"E2E smoke test passed on {base_url} (order {order_id} -> DELIVERED)")


def main():
    parser = argparse.ArgumentParser(description="Run end-to-end API smoke test")
    parser.add_argument("--base-url", default="http://127.0.0.1:5000")
    args = parser.parse_args()
    run_smoke_test(args.base_url.rstrip("/"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
