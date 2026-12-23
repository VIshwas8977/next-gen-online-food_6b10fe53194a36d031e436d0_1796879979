#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://127.0.0.1}"

echo "==> ApacheBench load test: ${BASE_URL}/api/health"
ab -n 500 -c 25 "${BASE_URL}/api/health"

echo "==> ApacheBench load test: ${BASE_URL}/api/restaurants"
ab -n 500 -c 25 "${BASE_URL}/api/restaurants"
