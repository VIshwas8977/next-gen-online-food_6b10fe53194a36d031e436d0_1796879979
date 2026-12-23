# SNS Notification Setup

- Topic Name: `FoodDeliveryOrderUpdates`
- Topic ARN: `arn:aws:sns:ap-south-2:353985366486:FoodDeliveryOrderUpdates`
- Region: `ap-south-2`

## Triggers in `sns_helper.py`

- `notify_order_placed(order)`: Called when a customer submits `POST /api/orders`. Sends subject `New Order Placed: <order_id>` with restaurant ID, total, and delivery address.
- `notify_order_status(order_id, new_status, rider_id)`: Called when a restaurant or delivery partner updates `PATCH /api/orders/<order_id>/status` (`PREPARING`, `PICKED_UP`, `DELIVERED`).
