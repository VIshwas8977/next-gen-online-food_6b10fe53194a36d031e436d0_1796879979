# DynamoDB Schema Overview

All 5 tables run in `ap-south-2` using on-demand billing (`PAY_PER_REQUEST`).

| Table | Partition Key | Sort Key | Global Secondary Indexes |
|---|---|---|---|
| `FoodDelivery_Users` | `user_id` (S) | - | `email-index` (`email`) |
| `FoodDelivery_Restaurants` | `restaurant_id` (S) | - | `owner-index` (`owner_id`) |
| `FoodDelivery_MenuItems` | `restaurant_id` (S) | `item_id` (S) | - |
| `FoodDelivery_Orders` | `order_id` (S) | - | `customer-orders-index` (`customer_id`, `timestamp`), `restaurant-orders-index` (`restaurant_id`, `timestamp`), `status-orders-index` (`status`, `timestamp`), `rider-orders-index` (`rider_id`, `timestamp`) |
| `FoodDelivery_Deliveries` | `delivery_id` (S) | - | `order-delivery-index` (`order_id`), `rider-deliveries-index` (`rider_id`) |

## Scripts

- `create_tables.py`: Creates all 5 tables and GSIs and waits until each table is active.
- `seed_data.py`: Inserts 3 demo user accounts (`customer`, `restaurant`, `delivery`), 3 restaurants, and 10 menu items.
