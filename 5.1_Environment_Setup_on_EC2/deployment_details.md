# Deployed Production App on AWS EC2

- Public URL: `http://18.61.33.185/`
- Health Endpoint: `http://18.61.33.185/api/health`
- Instance ID: `i-0120060449016ef31` (`t3.micro`, Ubuntu 24.04 LTS, `ap-south-2`)

## Production Stack

- **Gunicorn** (`food-delivery.service`): Runs `run:app` with 4 workers bound to `127.0.0.1:5000`, managed by systemd.
- **Nginx** (`food-delivery.conf`): Serves the built React static files from `/opt/food-delivery-app/frontend/dist` and proxies `/api/` requests to `http://127.0.0.1:5000`.
- **CloudWatch Agent** (`cloudwatch-agent-config.json`): Collects CPU, memory, and disk usage plus Gunicorn and Nginx logs (`/food-delivery-app/gunicorn`, `/food-delivery-app/nginx`).
- **CloudWatch Alarms** (`create-alarms.sh`): Configured 14 alarms (`FoodDelivery-EC2-HighCPU-*`, `FoodDelivery-EC2-StatusCheckFailed-*`, and DynamoDB read/write throttle and query latency alarms for all 4 tables).
