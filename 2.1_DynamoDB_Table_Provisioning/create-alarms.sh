#!/usr/bin/env bash
set -euo pipefail

AWS_REGION="${AWS_REGION:-$(aws configure get region 2>/dev/null || echo ap-south-1)}"
INSTANCE_ID="${1:-}"
SNS_TOPIC_ARN="${SNS_TOPIC_ARN:-}"

if [ -z "${INSTANCE_ID}" ]; then
    echo "Usage: SNS_TOPIC_ARN=arn:aws:sns:... $0 <EC2_INSTANCE_ID>"
    exit 1
fi

ALARM_ACTIONS=()
if [ -n "${SNS_TOPIC_ARN}" ]; then
    ALARM_ACTIONS=(--alarm-actions "${SNS_TOPIC_ARN}")
fi

echo "==> Creating EC2 CPU Utilization alarm (>80% for 2 consecutive 5-min periods)..."
aws cloudwatch put-metric-alarm \
    --region "${AWS_REGION}" \
    --alarm-name "FoodDelivery-EC2-HighCPU-${INSTANCE_ID}" \
    --alarm-description "Trigger when EC2 CPU exceeds 80%" \
    --namespace "AWS/EC2" \
    --metric-name "CPUUtilization" \
    --dimensions "Name=InstanceId,Value=${INSTANCE_ID}" \
    --statistic Average \
    --period 300 \
    --threshold 80 \
    --comparison-operator GreaterThanThreshold \
    --evaluation-periods 2 \
    "${ALARM_ACTIONS[@]}"

echo "==> Creating EC2 StatusCheckFailed alarm..."
aws cloudwatch put-metric-alarm \
    --region "${AWS_REGION}" \
    --alarm-name "FoodDelivery-EC2-StatusCheckFailed-${INSTANCE_ID}" \
    --alarm-description "Trigger on EC2 instance or system status check failure" \
    --namespace "AWS/EC2" \
    --metric-name "StatusCheckFailed" \
    --dimensions "Name=InstanceId,Value=${INSTANCE_ID}" \
    --statistic Maximum \
    --period 60 \
    --threshold 1 \
    --comparison-operator GreaterThanOrEqualToThreshold \
    --evaluation-periods 2 \
    "${ALARM_ACTIONS[@]}"

TABLES=(
    "FoodDelivery_Users"
    "FoodDelivery_Restaurants"
    "FoodDelivery_MenuItems"
    "FoodDelivery_Orders"
    "FoodDelivery_Deliveries"
)

for TABLE in "${TABLES[@]}"; do
    echo "==> Creating DynamoDB throttle & latency alarms for ${TABLE}..."
    aws cloudwatch put-metric-alarm \
        --region "${AWS_REGION}" \
        --alarm-name "FoodDelivery-DDB-ReadThrottle-${TABLE}" \
        --namespace "AWS/DynamoDB" \
        --metric-name "ReadThrottleEvents" \
        --dimensions "Name=TableName,Value=${TABLE}" \
        --statistic Sum \
        --period 60 \
        --threshold 1 \
        --comparison-operator GreaterThanOrEqualToThreshold \
        --evaluation-periods 1 \
        "${ALARM_ACTIONS[@]}"

    aws cloudwatch put-metric-alarm \
        --region "${AWS_REGION}" \
        --alarm-name "FoodDelivery-DDB-WriteThrottle-${TABLE}" \
        --namespace "AWS/DynamoDB" \
        --metric-name "WriteThrottleEvents" \
        --dimensions "Name=TableName,Value=${TABLE}" \
        --statistic Sum \
        --period 60 \
        --threshold 1 \
        --comparison-operator GreaterThanOrEqualToThreshold \
        --evaluation-periods 1 \
        "${ALARM_ACTIONS[@]}"

    aws cloudwatch put-metric-alarm \
        --region "${AWS_REGION}" \
        --alarm-name "FoodDelivery-DDB-HighLatency-${TABLE}" \
        --namespace "AWS/DynamoDB" \
        --metric-name "SuccessfulRequestLatency" \
        --dimensions "Name=TableName,Value=${TABLE}" "Name=Operation,Value=Query" \
        --statistic Average \
        --period 60 \
        --threshold 100 \
        --comparison-operator GreaterThanThreshold \
        --evaluation-periods 3 \
        "${ALARM_ACTIONS[@]}"
done

echo "==> CloudWatch alarms configured in region ${AWS_REGION}."
