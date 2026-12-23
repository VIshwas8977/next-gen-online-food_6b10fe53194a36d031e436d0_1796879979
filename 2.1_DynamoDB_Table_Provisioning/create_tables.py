import argparse
import os
import sys

import boto3
from botocore.exceptions import ClientError


TABLE_DEFINITIONS = [
    {
        "TableName": "FoodDelivery_Users",
        "KeySchema": [{"AttributeName": "user_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [
            {"AttributeName": "user_id", "AttributeType": "S"},
            {"AttributeName": "email", "AttributeType": "S"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "email-index",
                "KeySchema": [{"AttributeName": "email", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            }
        ],
        "BillingMode": "PAY_PER_REQUEST",
    },
    {
        "TableName": "FoodDelivery_Restaurants",
        "KeySchema": [{"AttributeName": "restaurant_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [
            {"AttributeName": "restaurant_id", "AttributeType": "S"},
            {"AttributeName": "owner_id", "AttributeType": "S"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "owner-index",
                "KeySchema": [{"AttributeName": "owner_id", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            }
        ],
        "BillingMode": "PAY_PER_REQUEST",
    },
    {
        "TableName": "FoodDelivery_MenuItems",
        "KeySchema": [
            {"AttributeName": "restaurant_id", "KeyType": "HASH"},
            {"AttributeName": "item_id", "KeyType": "RANGE"},
        ],
        "AttributeDefinitions": [
            {"AttributeName": "restaurant_id", "AttributeType": "S"},
            {"AttributeName": "item_id", "AttributeType": "S"},
        ],
        "BillingMode": "PAY_PER_REQUEST",
    },
    {
        "TableName": "FoodDelivery_Orders",
        "KeySchema": [{"AttributeName": "order_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [
            {"AttributeName": "order_id", "AttributeType": "S"},
            {"AttributeName": "customer_id", "AttributeType": "S"},
            {"AttributeName": "restaurant_id", "AttributeType": "S"},
            {"AttributeName": "rider_id", "AttributeType": "S"},
            {"AttributeName": "status", "AttributeType": "S"},
            {"AttributeName": "timestamp", "AttributeType": "S"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "customer-orders-index",
                "KeySchema": [
                    {"AttributeName": "customer_id", "KeyType": "HASH"},
                    {"AttributeName": "timestamp", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
            {
                "IndexName": "restaurant-orders-index",
                "KeySchema": [
                    {"AttributeName": "restaurant_id", "KeyType": "HASH"},
                    {"AttributeName": "timestamp", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
            {
                "IndexName": "status-orders-index",
                "KeySchema": [
                    {"AttributeName": "status", "KeyType": "HASH"},
                    {"AttributeName": "timestamp", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
            {
                "IndexName": "rider-orders-index",
                "KeySchema": [
                    {"AttributeName": "rider_id", "KeyType": "HASH"},
                    {"AttributeName": "timestamp", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
        "BillingMode": "PAY_PER_REQUEST",
    },
    {
        "TableName": "FoodDelivery_Deliveries",
        "KeySchema": [{"AttributeName": "delivery_id", "KeyType": "HASH"}],
        "AttributeDefinitions": [
            {"AttributeName": "delivery_id", "AttributeType": "S"},
            {"AttributeName": "order_id", "AttributeType": "S"},
            {"AttributeName": "rider_id", "AttributeType": "S"},
        ],
        "GlobalSecondaryIndexes": [
            {
                "IndexName": "order-delivery-index",
                "KeySchema": [{"AttributeName": "order_id", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            },
            {
                "IndexName": "rider-deliveries-index",
                "KeySchema": [{"AttributeName": "rider_id", "KeyType": "HASH"}],
                "Projection": {"ProjectionType": "ALL"},
            },
        ],
        "BillingMode": "PAY_PER_REQUEST",
    },
]


def ensure_tables(region: str) -> None:
    client = boto3.client("dynamodb", region_name=region)
    existing = set(client.list_tables().get("TableNames", []))
    waiter = client.get_waiter("table_exists")

    for definition in TABLE_DEFINITIONS:
        name = definition["TableName"]
        if name in existing:
            print(f"Table already exists: {name}")
            continue
        print(f"Creating table: {name}")
        client.create_table(**definition)
        waiter.wait(TableName=name, WaiterConfig={"Delay": 3, "MaxAttempts": 30})
        print(f"Table active: {name}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create DynamoDB tables for Food Delivery Platform")
    parser.add_argument("--region", default=os.getenv("AWS_REGION", "ap-south-2"))
    args = parser.parse_args()

    try:
        ensure_tables(args.region)
        print("All DynamoDB tables are ready.")
        return 0
    except ClientError as exc:
        print(f"AWS error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
