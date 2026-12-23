# IAM Policies & EC2 Provisioning Guide

## 1. IAM Policy and Role Configuration

No AWS access keys or secret keys are stored in the Flask code or `.env`. Boto3 uses the IAM instance profile attached to the EC2 instance.

- **Policy**: `FoodDeliveryAppPolicy` (`arn:aws:iam::353985366486:policy/FoodDeliveryAppPolicy`)
  - Grants `dynamodb:PutItem`, `GetItem`, `UpdateItem`, `DeleteItem`, `Query`, `Scan` only on `arn:aws:dynamodb:ap-south-2:353985366486:table/FoodDelivery_*` and `table/FoodDelivery_*/index/*`.
  - Grants `sns:Publish` and `sns:Subscribe` only on `arn:aws:sns:ap-south-2:353985366486:FoodDeliveryOrderUpdates`.
- **Role**: `FoodDeliveryEC2Role`
  - Trust policy (`ec2-trust-policy.json`): allows `ec2.amazonaws.com` to assume the role.
  - Attached policies: `FoodDeliveryAppPolicy` and `CloudWatchAgentServerPolicy`.
- **Instance Profile**: `FoodDeliveryEC2InstanceProfile` (attached to `i-0120060449016ef31`).

Setup command (`setup-aws-iam-sns.sh`):
```bash
export AWS_REGION=ap-south-2
bash setup-aws-iam-sns.sh
```

## 2. Security Group Configuration (`food-delivery-ec2-sg` / `sg-0bd8370a104acf317`)

- Inbound TCP `22` (SSH): Restricted to admin IP (`/32`).
- Inbound TCP `80` (HTTP): `0.0.0.0/0` (Nginx serves React frontend and proxies `/api/*`).
- Inbound TCP `443` (HTTPS): `0.0.0.0/0`.

## 3. EC2 Instance Provisioning (`i-0120060449016ef31`)

- **AMI**: Ubuntu Server 24.04 LTS (`ami-0a8e52c55416a7f9f`)
- **Instance Type**: `t3.micro` (20 GB `gp3` root EBS volume)
- **Region**: `ap-south-2`

Launch command:
```bash
aws ec2 run-instances \
  --region ap-south-2 \
  --image-id ami-0a8e52c55416a7f9f \
  --instance-type t3.micro \
  --key-name food-delivery-key \
  --security-group-ids sg-0bd8370a104acf317 \
  --iam-instance-profile Name=FoodDeliveryEC2InstanceProfile \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=food-delivery-app}]'
```

## 4. Server Bootstrap (`setup-ubuntu.sh`)

Run on the EC2 instance as `ubuntu`:
```bash
sudo bash setup-ubuntu.sh
```
This installs Python 3, `venv`, Gunicorn, Node.js 20, Nginx, builds `frontend/dist`, enables `food-delivery.service` + `nginx`, and starts the Amazon CloudWatch Agent.
