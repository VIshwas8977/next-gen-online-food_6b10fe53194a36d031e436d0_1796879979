#!/usr/bin/env bash
set -euo pipefail

AWS_REGION="${AWS_REGION:-$(aws configure get region 2>/dev/null | tr -d '\r' || echo ap-south-1)}"
AWS_REGION="${AWS_REGION:-ap-south-1}"
POLICY_NAME="FoodDeliveryAppPolicy"
ROLE_NAME="FoodDeliveryEC2Role"
INSTANCE_PROFILE_NAME="FoodDeliveryEC2InstanceProfile"
SNS_TOPIC_NAME="FoodDeliveryOrderUpdates"
SG_NAME="food-delivery-ec2-sg"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
IAM_DIR="$(cd "${SCRIPT_DIR}/../iam" && pwd)"

to_file_uri() {
    local path="$1"
    if command -v cygpath >/dev/null 2>&1; then
        echo "file://$(cygpath -m "${path}")"
    else
        echo "file://${path}"
    fi
}

echo "==> Resolving AWS Account ID..."
AWS_ACCOUNT_ID="$(aws sts get-caller-identity --query Account --output text | tr -d '\r')"
echo "    Account: ${AWS_ACCOUNT_ID} | Region: ${AWS_REGION}"

# Render least-privilege policy with exact Account ID and Region
RENDERED_POLICY="$(mktemp)"
trap 'rm -f "${RENDERED_POLICY}"' EXIT
sed -e "s/\${AWS_REGION}/${AWS_REGION}/g" -e "s/\${AWS_ACCOUNT_ID}/${AWS_ACCOUNT_ID}/g" \
    "${IAM_DIR}/food-delivery-app-policy.json" > "${RENDERED_POLICY}"

RENDERED_POLICY_URI="$(to_file_uri "${RENDERED_POLICY}")"
TRUST_POLICY_URI="$(to_file_uri "${IAM_DIR}/ec2-trust-policy.json")"

POLICY_ARN="arn:aws:iam::${AWS_ACCOUNT_ID}:policy/${POLICY_NAME}"
if aws iam get-policy --policy-arn "${POLICY_ARN}" >/dev/null 2>&1; then
    echo "==> Updating IAM Policy ${POLICY_NAME}..."
    aws iam create-policy-version \
        --policy-arn "${POLICY_ARN}" \
        --policy-document "${RENDERED_POLICY_URI}" \
        --set-as-default >/dev/null
else
    echo "==> Creating IAM Policy ${POLICY_NAME}..."
    aws iam create-policy \
        --policy-name "${POLICY_NAME}" \
        --description "Least-privilege DynamoDB and SNS access for Food Delivery EC2 app" \
        --policy-document "${RENDERED_POLICY_URI}" >/dev/null
fi

if aws iam get-role --role-name "${ROLE_NAME}" >/dev/null 2>&1; then
    echo "==> IAM Role ${ROLE_NAME} already exists."
else
    echo "==> Creating IAM Role ${ROLE_NAME}..."
    aws iam create-role \
        --role-name "${ROLE_NAME}" \
        --assume-role-policy-document "${TRUST_POLICY_URI}" \
        --description "EC2 role for Food Delivery Platform backend" >/dev/null
fi

echo "==> Attaching policies to ${ROLE_NAME}..."
aws iam attach-role-policy --role-name "${ROLE_NAME}" --policy-arn "${POLICY_ARN}"
aws iam attach-role-policy --role-name "${ROLE_NAME}" --policy-arn "arn:aws:iam::aws:policy/CloudWatchAgentServerPolicy"

if aws iam get-instance-profile --instance-profile-name "${INSTANCE_PROFILE_NAME}" >/dev/null 2>&1; then
    echo "==> Instance profile ${INSTANCE_PROFILE_NAME} already exists."
else
    echo "==> Creating Instance Profile ${INSTANCE_PROFILE_NAME}..."
    aws iam create-instance-profile --instance-profile-name "${INSTANCE_PROFILE_NAME}" >/dev/null
    aws iam add-role-to-instance-profile \
        --instance-profile-name "${INSTANCE_PROFILE_NAME}" \
        --role-name "${ROLE_NAME}"
fi

echo "==> Creating / retrieving SNS Topic ${SNS_TOPIC_NAME}..."
SNS_TOPIC_ARN="$(aws sns create-topic --region "${AWS_REGION}" --name "${SNS_TOPIC_NAME}" --query TopicArn --output text | tr -d '\r')"

echo "==> Checking Security Group ${SG_NAME}..."
VPC_ID="$(aws ec2 describe-vpcs --region "${AWS_REGION}" --filters Name=isDefault,Values=true --query 'Vpcs[0].VpcId' --output text | tr -d '\r')"
SG_ID="$(aws ec2 describe-security-groups --region "${AWS_REGION}" --filters "Name=group-name,Values=${SG_NAME}" "Name=vpc-id,Values=${VPC_ID}" --query 'SecurityGroups[0].GroupId' --output text 2>/dev/null | tr -d '\r' || true)"

if [ -z "${SG_ID}" ] || [ "${SG_ID}" = "None" ]; then
    SG_ID="$(aws ec2 create-security-group \
        --region "${AWS_REGION}" \
        --group-name "${SG_NAME}" \
        --description "Allow HTTP/HTTPS (public) and SSH (admin IP) for Food Delivery EC2" \
        --vpc-id "${VPC_ID}" \
        --query GroupId --output text | tr -d '\r')"

    MY_IP="$(curl -s https://checkip.amazonaws.com)/32"
    aws ec2 authorize-security-group-ingress --region "${AWS_REGION}" --group-id "${SG_ID}" --protocol tcp --port 22 --cidr "${MY_IP}"
    aws ec2 authorize-security-group-ingress --region "${AWS_REGION}" --group-id "${SG_ID}" --protocol tcp --port 80 --cidr "0.0.0.0/0"
    aws ec2 authorize-security-group-ingress --region "${AWS_REGION}" --group-id "${SG_ID}" --protocol tcp --port 443 --cidr "0.0.0.0/0"
    echo "    Created Security Group ${SG_ID} (SSH restricted to ${MY_IP}, HTTP/HTTPS open)"
else
    echo "    Security Group ${SG_ID} already exists."
fi

echo ""
echo "=========================================="
echo "Member 1 AWS Provisioning Complete"
echo "=========================================="
echo "Policy ARN       : ${POLICY_ARN}"
echo "IAM Role         : ${ROLE_NAME}"
echo "Instance Profile : ${INSTANCE_PROFILE_NAME}"
echo "SNS Topic ARN    : ${SNS_TOPIC_ARN}"
echo "Security Group   : ${SG_ID}"
