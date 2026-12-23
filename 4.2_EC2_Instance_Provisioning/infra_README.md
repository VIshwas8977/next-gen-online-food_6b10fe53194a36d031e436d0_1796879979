# Infrastructure & Deployment (`infra/`)

AWS infrastructure, server provisioning, reverse proxy, and monitoring configuration for the Food Delivery Platform.

## IAM & Security

- `iam/food-delivery-app-policy.json`: IAM policy (`FoodDeliveryAppPolicy`) granting `PutItem`, `GetItem`, `UpdateItem`, `DeleteItem`, `Query`, and `Scan` on `FoodDelivery_*` DynamoDB tables and indexes, plus `Publish` and `Subscribe` on the `FoodDeliveryOrderUpdates` SNS topic.
- `iam/ec2-trust-policy.json`: Trust policy allowing EC2 instances to assume `FoodDeliveryEC2Role`.
- `scripts/setup-aws-iam-sns.sh`: Provisions `FoodDeliveryAppPolicy`, `FoodDeliveryEC2Role` (with `CloudWatchAgentServerPolicy`), `FoodDeliveryEC2InstanceProfile`, `FoodDeliveryOrderUpdates` SNS topic, and the `food-delivery-ec2-sg` security group (ports 22, 80, 443).

## EC2, Gunicorn & Nginx

- `ec2/setup-ubuntu.sh`: Ubuntu 24.04 LTS setup script installing Python 3, venv, Gunicorn, Node.js 20, Nginx, and the CloudWatch Agent.
- `ec2/food-delivery.service`: Systemd unit running Gunicorn on `127.0.0.1:5000` with 4 workers.
- `nginx/food-delivery.conf`: Nginx configuration serving the built React app (`frontend/dist`) and proxying `/api/` traffic to `127.0.0.1:5000`.

## CloudWatch

- `cloudwatch/cloudwatch-agent-config.json`: CloudWatch Agent config collecting EC2 CPU, memory, and disk metrics along with Gunicorn and Nginx logs (`/food-delivery-app/gunicorn`, `/food-delivery-app/nginx`).
- `cloudwatch/create-alarms.sh`: Configures CloudWatch alarms for EC2 CPU utilization, instance status checks, and DynamoDB read/write throttling and query latency.
