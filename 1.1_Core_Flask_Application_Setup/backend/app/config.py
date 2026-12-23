import os


class Config:
    AWS_REGION = os.getenv("AWS_REGION", "ap-south-2")
    SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN", "")

    JWT_SECRET = os.getenv("JWT_SECRET", "change-this-in-production")
    JWT_EXPIRY_HOURS = int(os.getenv("JWT_EXPIRY_HOURS", "24"))

    USERS_TABLE = os.getenv("USERS_TABLE", "FoodDelivery_Users")
    RESTAURANTS_TABLE = os.getenv("RESTAURANTS_TABLE", "FoodDelivery_Restaurants")
    MENU_TABLE = os.getenv("MENU_TABLE", "FoodDelivery_MenuItems")
    ORDERS_TABLE = os.getenv("ORDERS_TABLE", "FoodDelivery_Orders")
    DELIVERIES_TABLE = os.getenv("DELIVERIES_TABLE", "FoodDelivery_Deliveries")
