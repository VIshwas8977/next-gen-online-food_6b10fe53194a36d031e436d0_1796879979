#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/opt/food-delivery-app"
LOG_DIR="/var/log/food-delivery"
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

sudo apt-get update -y
sudo apt-get install -y python3 python3-pip python3-venv nginx git curl unzip apache2-utils

if ! command -v node >/dev/null 2>&1; then
    curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
    sudo apt-get install -y nodejs
fi

sudo mkdir -p "${APP_DIR}" "${LOG_DIR}"
sudo chown -R ubuntu:www-data "${APP_DIR}" "${LOG_DIR}"

if [ "${REPO_DIR}" != "${APP_DIR}" ]; then
    sudo rsync -av --exclude 'venv' --exclude '.venv' --exclude 'node_modules' --exclude '.git' --exclude 'backend/.env' "${REPO_DIR}/" "${APP_DIR}/"
    sudo chown -R ubuntu:www-data "${APP_DIR}"
fi

if [ -d "${APP_DIR}/backend" ]; then
    python3 -m venv "${APP_DIR}/backend/venv"
    "${APP_DIR}/backend/venv/bin/pip" install -r "${APP_DIR}/backend/requirements.txt"
    "${APP_DIR}/backend/venv/bin/pip" install gunicorn

    if [ ! -f "${APP_DIR}/backend/.env" ] && [ -f "${APP_DIR}/backend/.env.example" ]; then
        cp "${APP_DIR}/backend/.env.example" "${APP_DIR}/backend/.env"
    fi
fi

if [ -f "${APP_DIR}/frontend/package.json" ]; then
    cd "${APP_DIR}/frontend"
    npm install
    npm run build
else
    mkdir -p "${APP_DIR}/frontend/dist"
    echo "<h1>Food Delivery Platform</h1>" > "${APP_DIR}/frontend/dist/index.html"
fi

sudo cp "${APP_DIR}/infra/ec2/food-delivery.service" /etc/systemd/system/food-delivery.service
sudo systemctl daemon-reload
sudo systemctl enable food-delivery
if [ -f "${APP_DIR}/backend/run.py" ]; then
    sudo systemctl restart food-delivery
fi

sudo cp "${APP_DIR}/infra/nginx/food-delivery.conf" /etc/nginx/sites-available/food-delivery
sudo ln -sf /etc/nginx/sites-available/food-delivery /etc/nginx/sites-enabled/food-delivery
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl enable nginx
sudo systemctl restart nginx

CW_DEB="/tmp/amazon-cloudwatch-agent.deb"
ARCH="$(dpkg --print-architecture)"
curl -fsSL "https://amazoncloudwatch-agent.s3.amazonaws.com/ubuntu/${ARCH}/latest/amazon-cloudwatch-agent.deb" -o "${CW_DEB}"
sudo dpkg -i -E "${CW_DEB}"
rm -f "${CW_DEB}"

sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
    -a fetch-config \
    -m ec2 \
    -s \
    -c "file:${APP_DIR}/infra/cloudwatch/cloudwatch-agent-config.json"

echo "Setup finished."
