# AWS Deployment Configuration for Cryptocurrency ETL Pipeline

## Architecture Overview

```
AWS ECS Fargate (Airflow)
    ↓
ETL Pipeline
    ↓
Snowflake Data Warehouse
```

## Prerequisites

- AWS Account with appropriate permissions
- AWS CLI configured
- Docker installed
- Terraform (optional, for infrastructure as code)

## Deployment Options

### Option 1: AWS ECS Fargate (Recommended)

Deploy Airflow on ECS Fargate for serverless container orchestration.

#### Step 1: Build and Push Docker Image

```bash
# Login to AWS ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Create ECR repository
aws ecr create-repository --repository-name crypto-etl-pipeline

# Build image
docker build -t crypto-etl-pipeline .

# Tag image
docker tag crypto-etl-pipeline:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/crypto-etl-pipeline:latest

# Push to ECR
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/crypto-etl-pipeline:latest
```

#### Step 2: Create ECS Task Definition

Create `ecs-task-definition.json`:

```json
{
  "family": "crypto-etl-airflow",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "2048",
  "memory": "4096",
  "containerDefinitions": [
    {
      "name": "airflow-webserver",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/crypto-etl-pipeline:latest",
      "portMappings": [
        {
          "containerPort": 8080,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "AIRFLOW__CORE__EXECUTOR", "value": "LocalExecutor"}
      ],
      "secrets": [
        {"name": "SNOWFLAKE_PASSWORD", "valueFrom": "arn:aws:secretsmanager:us-east-1:xxx:secret:snowflake-xxx"},
        {"name": "KAGGLE_KEY", "valueFrom": "arn:aws:secretsmanager:us-east-1:xxx:secret:kaggle-xxx"}
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/crypto-etl",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "airflow"
        }
      }
    }
  ]
}
```

#### Step 3: Deploy to ECS

```bash
# Register task definition
aws ecs register-task-definition --cli-input-json file://ecs-task-definition.json

# Create ECS cluster
aws ecs create-cluster --cluster-name crypto-etl-cluster

# Create ECS service
aws ecs create-service \
  --cluster crypto-etl-cluster \
  --service-name airflow-service \
  --task-definition crypto-etl-airflow \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
```

### Option 2: AWS MWAA (Managed Workflows for Apache Airflow)

Use AWS's fully managed Airflow service.

#### Setup Steps:

1. **Create S3 Bucket for DAGs**:
```bash
aws s3 mb s3://crypto-etl-dags-bucket
aws s3 sync ./dags s3://crypto-etl-dags-bucket/dags/
```

2. **Create MWAA Environment**:
```bash
aws mwaa create-environment \
  --name crypto-etl-environment \
  --airflow-version 2.8.1 \
  --source-bucket-arn arn:aws:s3:::crypto-etl-dags-bucket \
  --dag-s3-path dags/ \
  --execution-role-arn arn:aws:iam::xxx:role/mwaa-execution-role \
  --network-configuration SubnetIds=subnet-xxx,subnet-yyy,SecurityGroupIds=sg-xxx
```

3. **Store Secrets in AWS Secrets Manager**:
```bash
# Snowflake credentials
aws secretsmanager create-secret \
  --name crypto-etl/snowflake \
  --secret-string '{"account":"xxx","user":"xxx","password":"xxx","database":"CRYPTO_DB","schema":"PUBLIC","warehouse":"COMPUTE_WH"}'

# Kaggle credentials
aws secretsmanager create-secret \
  --name crypto-etl/kaggle \
  --secret-string '{"username":"xxx","key":"xxx"}'
```

### Option 3: AWS EC2 (Traditional)

Deploy on EC2 instances for full control.

```bash
# Launch EC2 instance
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \
  --instance-type t3.medium \
  --key-name my-key-pair \
  --security-group-ids sg-xxx \
  --subnet-id subnet-xxx \
  --user-data file://install-airflow.sh

# SSH and setup
ssh -i my-key-pair.pem ec2-user@<instance-ip>
git clone <repo-url>
cd Crypto
docker-compose up -d
```

## Environment Configuration

Create `.env` file with credentials:

```bash
# Snowflake
SNOWFLAKE_ACCOUNT=your-account
SNOWFLAKE_USER=your-user
SNOWFLAKE_PASSWORD=your-password
SNOWFLAKE_DATABASE=CRYPTO_DB
SNOWFLAKE_SCHEMA=PUBLIC
SNOWFLAKE_WAREHOUSE=COMPUTE_WH

# Kaggle
KAGGLE_USERNAME=your-username
KAGGLE_KEY=your-api-key

# Airflow
AIRFLOW_UID=50000
_AIRFLOW_WWW_USER_USERNAME=admin
_AIRFLOW_WWW_USER_PASSWORD=admin123
```

## Monitoring & Logging

### CloudWatch Logs

```bash
# Create log group
aws logs create-log-group --log-group-name /ecs/crypto-etl

# View logs
aws logs tail /ecs/crypto-etl --follow
```

### Airflow UI

Access at: `http://<load-balancer-dns>:8080`
- Username: `admin`
- Password: `admin123` (change in production)

## Cost Optimization

1. **Use Fargate Spot**: 70% cost savings
2. **Right-size resources**: Start with 2 vCPU, 4GB RAM
3. **Schedule scaling**: Scale down during off-hours
4. **Use S3 Lifecycle policies**: Archive old data

## Security Best Practices

1. **Use AWS Secrets Manager** for credentials
2. **Enable VPC endpoints** for private connectivity
3. **Use IAM roles** instead of access keys
4. **Enable encryption** at rest and in transit
5. **Implement least privilege** access policies

## CI/CD Pipeline

### GitHub Actions Workflow

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to AWS

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v1
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1
      
      - name: Build and push Docker image
        run: |
          aws ecr get-login-password | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
          docker build -t crypto-etl-pipeline .
          docker tag crypto-etl-pipeline:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/crypto-etl-pipeline:latest
          docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/crypto-etl-pipeline:latest
      
      - name: Update ECS service
        run: |
          aws ecs update-service --cluster crypto-etl-cluster --service airflow-service --force-new-deployment
```

## Troubleshooting

### Common Issues

1. **Task failures**: Check CloudWatch logs
2. **Connection timeouts**: Verify security groups and network configuration
3. **Out of memory**: Increase task memory allocation
4. **Slow extraction**: Implement rate limiting and retry logic

### Health Checks

```bash
# Check ECS service status
aws ecs describe-services --cluster crypto-etl-cluster --services airflow-service

# Check task status
aws ecs list-tasks --cluster crypto-etl-cluster

# View task logs
aws logs tail /ecs/crypto-etl --follow
```

## Scaling

### Horizontal Scaling

```bash
# Scale ECS service
aws ecs update-service --cluster crypto-etl-cluster --service airflow-service --desired-count 3
```

### Vertical Scaling

Update task definition with more CPU/memory and redeploy.

## Backup & Disaster Recovery

1. **Enable S3 versioning** for DAGs
2. **Regular RDS snapshots** for Airflow metadata
3. **Cross-region replication** for critical data
4. **Document recovery procedures**

## Support

For issues or questions:
- Check CloudWatch logs
- Review Airflow task logs in UI
- Contact: data-engineering@example.com
