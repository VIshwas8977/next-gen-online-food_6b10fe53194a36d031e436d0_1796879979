# Food Delivery Platform

Online food delivery platform built with React, Tailwind CSS, Flask, DynamoDB, and Amazon SNS, deployed on AWS EC2 with Gunicorn, Nginx, and CloudWatch.

## Architecture

- **Cloud & DevOps (`infra/`)**: Least-privilege IAM role (`FoodDeliveryEC2Role`) attached to EC2, Ubuntu 24.04 setup, Gunicorn systemd service, Nginx reverse proxy, and CloudWatch metrics/alarms.
- **Database & Messaging (`backend/`)**: Four DynamoDB on-demand tables (`FoodDelivery_Users`, `FoodDelivery_Restaurants`, `FoodDelivery_MenuItems`, `FoodDelivery_Orders` with GSIs) and `FoodDeliveryOrderUpdates` SNS topic.
- **Backend API (`backend/`)**: Flask REST API with JWT authentication, role-based access control (`customer`, `restaurant`, `delivery`), menu CRUD, and order lifecycle endpoints.
- **Frontend (`frontend/`)**: React + Tailwind CSS application with customer storefront, restaurant dashboard, and delivery partner dashboard.

## Team

| Member | Name | GitHub | Role | Responsibilities |
|---|---|---|---|---|
| Member 1 | Vishwas B S *(Team Leader)* | [@VIshwas8977](https://github.com/VIshwas8977) | Cloud & DevOps | AWS IAM roles/policies, EC2 Ubuntu setup, Nginx + Gunicorn config, CloudWatch metrics |
| Member 2 | Anusha | [@Anushkared](https://github.com/Anushkared) | Database & Messaging | DynamoDB tables + GSIs, boto3 connection helpers, AWS SNS topic & alert triggers |
| Member 3 | Shivane Kottur | [@shivkottur04](https://github.com/shivkottur04) | Backend (Auth & Core) | Flask app setup, JWT login/register, role-based access (`customer`, `restaurant`, `delivery`) |
| Member 4 | Aisha | [@aisha1390](https://github.com/aisha1390) | Backend (Business Logic) | Menu CRUD APIs, order placement, order status updates, Postman collection for testing |
| Member 5 | Varshitha | [@varshitha6606-rgb](https://github.com/varshitha6606-rgb) | Frontend (Customer & Auth) | React + Tailwind setup, Login/Signup pages, restaurant list, cart, and order tracking |
| Member 6 | Kavya | [@Ammu157](https://github.com/Ammu157) | Frontend (Dashboards & QA) | Restaurant menu/order dashboard, Delivery partner dashboard, load testing (`ab`/`locust`) |

## Structure

```text
food-delivery-app/
├── infra/
├── backend/
├── frontend/
├── CONTRIBUTORS.md
└── README.md
```
