# Project Report: Online Food Delivery Platform

## 1. Overview
This project is a multi-role online food delivery web application built with React, Tailwind CSS, Flask, Amazon DynamoDB, Amazon SNS, and AWS EC2 (`ap-south-2`). It supports three roles: Customer, Restaurant Owner, and Delivery Partner.

## 2. Team Roles
- **Vishwas B S (Team Leader)** — IAM policy/role, EC2 Ubuntu setup, Nginx + Gunicorn, CloudWatch metrics & alarms
- **Anusha** — DynamoDB tables and GSIs, Boto3 setup, Amazon SNS topic and notifications
- **Shivane Kottur** — Flask app factory, JWT authentication, role-based access control
- **Aisha** — Restaurant and Menu CRUD APIs, Order placement & status endpoints, Postman collection
- **Varshitha** — React + Tailwind setup, Login/Signup, Restaurant list, Menu, Cart, Order tracking
- **Kavya** — Restaurant Dashboard, Delivery Partner Dashboard, E2E & load testing (`ab` / `locust`)

## 3. Architecture
- **Frontend**: React + Vite + Tailwind CSS served as static files by Nginx (`http://18.61.33.185/`).
- **Backend**: Flask REST API running via Gunicorn (`127.0.0.1:5000`) behind Nginx reverse proxy (`/api/*`).
- **Database**: Amazon DynamoDB (on-demand `PAY_PER_REQUEST`) across 5 tables:
  - `FoodDelivery_Users` (`user_id` PK, `email-index` GSI)
  - `FoodDelivery_Restaurants` (`restaurant_id` PK, `owner-index` GSI)
  - `FoodDelivery_MenuItems` (`restaurant_id` PK, `item_id` SK)
  - `FoodDelivery_Orders` (`order_id` PK, `customer-orders-index`, `restaurant-orders-index`, `status-orders-index`, `rider-orders-index` GSIs)
  - `FoodDelivery_Deliveries` (`delivery_id` PK, `order-delivery-index`, `rider-deliveries-index` GSIs)
- **Messaging**: Amazon SNS topic `FoodDeliveryOrderUpdates` sends order placement and status change notifications.
- **Security**: EC2 uses IAM instance profile `FoodDeliveryEC2InstanceProfile` (`FoodDeliveryEC2Role` with `FoodDeliveryAppPolicy`) instead of hardcoded AWS access keys. Passwords are hashed with Werkzeug and sessions use HS256 JWT tokens.

## 4. API Summary
- `GET /api/health` — Health check
- `POST /api/auth/register`, `POST /api/auth/login`, `GET/PATCH /api/auth/me` — Auth and profile
- `GET/POST /api/restaurants`, `GET /api/restaurants/mine`, `PATCH /api/restaurants/<id>` — Restaurant management
- `GET/POST /api/restaurants/<id>/menu`, `PATCH/DELETE /api/restaurants/<id>/menu/<item_id>` — Menu CRUD
- `POST /api/orders`, `GET /api/orders`, `PATCH /api/orders/<id>/status` — Order placement, role-based listing, and status workflow (`PLACED` -> `PREPARING` -> `PICKED_UP` -> `DELIVERED`)
- `GET /api/deliveries` — Delivery records assigned to the logged-in delivery partner

## 5. Deployment & Monitoring
- Deployed on Ubuntu 24.04 EC2 instance `i-0120060449016ef31` (`t3.micro`) at `http://18.61.33.185/`.
- Security group `sg-0bd8370a104acf317` allows HTTP (80) and HTTPS (443) publicly and restricts SSH (22) to admin IP.
- Amazon CloudWatch Agent ships EC2 CPU/memory/disk metrics and Nginx/Gunicorn logs; 17 CloudWatch alarms monitor EC2 health and DynamoDB throttling/latency across all 5 tables.

## 6. Testing Summary
- **Unit tests (`pytest`)**: 3/3 passed (`test_health`, `test_auth_and_roles`, `test_menu_and_order_lifecycle`).
- **Live E2E test (`qa/e2e_smoke.py`)**: Verified full workflow on `http://18.61.33.185` across customer, restaurant, and delivery roles through `DELIVERED` and `FoodDelivery_Deliveries` tracking.
- **Load test (`ab -n 500 -c 25`)**:
  - `/api/health`: 500/500 succeeded, 0 failed, 2222.19 req/sec, 11.25 ms mean latency.
  - `/api/restaurants`: 500/500 succeeded, 0 failed, 392.99 req/sec, 63.615 ms mean latency.
