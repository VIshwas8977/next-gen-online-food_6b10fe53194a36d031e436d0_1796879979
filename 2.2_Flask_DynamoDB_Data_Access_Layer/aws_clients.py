import boto3

from app.config import Config

dynamodb = boto3.resource("dynamodb", region_name=Config.AWS_REGION)
sns_client = boto3.client("sns", region_name=Config.AWS_REGION)

users_table = dynamodb.Table(Config.USERS_TABLE)
restaurants_table = dynamodb.Table(Config.RESTAURANTS_TABLE)
menu_table = dynamodb.Table(Config.MENU_TABLE)
orders_table = dynamodb.Table(Config.ORDERS_TABLE)
deliveries_table = dynamodb.Table(Config.DELIVERIES_TABLE)

SNS_TOPIC_ARN = Config.SNS_TOPIC_ARN
