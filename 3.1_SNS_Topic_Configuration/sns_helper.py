import logging

from botocore.exceptions import BotoCoreError, ClientError

from app.aws_clients import SNS_TOPIC_ARN, sns_client

logger = logging.getLogger(__name__)


def publish_order_notification(subject: str, message: str, topic_arn: str | None = None) -> str | None:
    """Publish an order update message to Amazon SNS if a topic ARN is configured."""
    target_arn = topic_arn or SNS_TOPIC_ARN
    if not target_arn:
        return None

    try:
        response = sns_client.publish(
            TopicArn=target_arn,
            Subject=subject[:100],
            Message=message,
        )
        return response.get("MessageId")
    except (ClientError, BotoCoreError) as exc:
        logger.warning("Failed to publish SNS message: %s", exc)
        return None


def notify_order_placed(order: dict, topic_arn: str | None = None) -> str | None:
    order_id = order["order_id"]
    subject = f"New Order Placed: {order_id[:8]}"
    message = (
        f"Order {order_id} placed for restaurant {order['restaurant_id']}. "
        f"Total: {order['total']}. Address: {order.get('delivery_address', 'N/A')}"
    )
    return publish_order_notification(subject, message, topic_arn=topic_arn)


def notify_order_status(order_id: str, new_status: str, rider_id: str | None = None, topic_arn: str | None = None) -> str | None:
    subject = f"Order {order_id[:8]} Update"
    message = f"Order {order_id} status is now {new_status}."
    if rider_id:
        message += f" Assigned rider: {rider_id}."
    return publish_order_notification(subject, message, topic_arn=topic_arn)
