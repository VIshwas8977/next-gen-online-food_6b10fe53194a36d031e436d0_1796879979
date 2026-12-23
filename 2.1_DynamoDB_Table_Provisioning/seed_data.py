import argparse
from datetime import datetime, timezone
from decimal import Decimal
import os
import sys

import boto3
from botocore.exceptions import ClientError
from werkzeug.security import generate_password_hash


SAMPLE_USERS = [
    {
        "user_id": "demo-customer-1",
        "name": "Demo Customer",
        "email": "customer@fooddelivery.local",
        "password_hash": generate_password_hash("password123"),
        "role": "customer",
        "phone": "9876543210",
        "address": "12 MG Road, Hyderabad",
    },
    {
        "user_id": "demo-owner-1",
        "name": "Spice Hub Owner",
        "email": "restaurant@fooddelivery.local",
        "password_hash": generate_password_hash("password123"),
        "role": "restaurant",
        "phone": "9876543211",
        "address": "Banjara Hills, Hyderabad",
    },
    {
        "user_id": "demo-rider-1",
        "name": "Demo Rider",
        "email": "rider@fooddelivery.local",
        "password_hash": generate_password_hash("password123"),
        "role": "delivery",
        "phone": "9876543212",
        "address": "Madhapur, Hyderabad",
    },
]

SAMPLE_RESTAURANTS = [
    {
        "restaurant_id": "rest-spice-hub",
        "owner_id": "demo-owner-1",
        "name": "Spice Hub Kitchen",
        "address": "Road No 12, Banjara Hills, Hyderabad",
        "cuisine": "North Indian",
        "is_open": True,
    },
    {
        "restaurant_id": "rest-biryani-house",
        "owner_id": "demo-owner-1",
        "name": "Deccan Biryani House",
        "address": "Jubilee Hills Checkpost, Hyderabad",
        "cuisine": "Hyderabadi",
        "is_open": True,
    },
    {
        "restaurant_id": "rest-dosa-corner",
        "owner_id": "demo-owner-1",
        "name": "Tiffin & Dosa Corner",
        "address": "Hitech City Main Rd, Hyderabad",
        "cuisine": "South Indian",
        "is_open": True,
    },
]

SAMPLE_MENU_ITEMS = [
    {"restaurant_id": "rest-spice-hub", "item_id": "item-sh-1", "name": "Paneer Butter Masala", "price": Decimal("240.00"), "category": "Main Course", "available": True},
    {"restaurant_id": "rest-spice-hub", "item_id": "item-sh-2", "name": "Garlic Naan (2 pcs)", "price": Decimal("90.00"), "category": "Breads", "available": True},
    {"restaurant_id": "rest-spice-hub", "item_id": "item-sh-3", "name": "Dal Tadka", "price": Decimal("180.00"), "category": "Main Course", "available": True},
    {"restaurant_id": "rest-spice-hub", "item_id": "item-sh-4", "name": "Mango Lassi", "price": Decimal("85.00"), "category": "Beverages", "available": True},
    {"restaurant_id": "rest-biryani-house", "item_id": "item-bh-1", "name": "Hyderabadi Chicken Dum Biryani", "price": Decimal("290.00"), "category": "Biryani", "available": True},
    {"restaurant_id": "rest-biryani-house", "item_id": "item-bh-2", "name": "Veg Zafrani Biryani", "price": Decimal("220.00"), "category": "Biryani", "available": True},
    {"restaurant_id": "rest-biryani-house", "item_id": "item-bh-3", "name": "Double Ka Meetha", "price": Decimal("110.00"), "category": "Desserts", "available": True},
    {"restaurant_id": "rest-dosa-corner", "item_id": "item-dc-1", "name": "Masala Dosa", "price": Decimal("95.00"), "category": "Tiffins", "available": True},
    {"restaurant_id": "rest-dosa-corner", "item_id": "item-dc-2", "name": "Ghee Podi Idli", "price": Decimal("80.00"), "category": "Tiffins", "available": True},
    {"restaurant_id": "rest-dosa-corner", "item_id": "item-dc-3", "name": "Filter Coffee", "price": Decimal("45.00"), "category": "Beverages", "available": True},
]


def seed_all(region: str) -> None:
    dynamodb = boto3.resource("dynamodb", region_name=region)
    users_table = dynamodb.Table("FoodDelivery_Users")
    restaurants_table = dynamodb.Table("FoodDelivery_Restaurants")
    menu_table = dynamodb.Table("FoodDelivery_MenuItems")
    now = datetime.now(timezone.utc).isoformat()

    for user in SAMPLE_USERS:
        users_table.put_item(Item={**user, "created_at": now})
    print(f"Seeded {len(SAMPLE_USERS)} users.")

    for rest in SAMPLE_RESTAURANTS:
        restaurants_table.put_item(Item={**rest, "created_at": now})
    print(f"Seeded {len(SAMPLE_RESTAURANTS)} restaurants.")

    with menu_table.batch_writer() as batch:
        for item in SAMPLE_MENU_ITEMS:
            batch.put_item(Item=item)
    print(f"Seeded {len(SAMPLE_MENU_ITEMS)} menu items.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Seed sample data into DynamoDB tables")
    parser.add_argument("--region", default=os.getenv("AWS_REGION", "ap-south-2"))
    args = parser.parse_args()

    try:
        seed_all(args.region)
        return 0
    except ClientError as exc:
        print(f"AWS error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
