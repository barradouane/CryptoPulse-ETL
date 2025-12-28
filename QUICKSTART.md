# 🚀 Quick Start Guide: Deploy to AWS with Airflow

## Prerequisites Checklist

- [ ] AWS Account with admin access
- [ ] AWS CLI installed and configured (`aws configure`)
- [ ] Docker Desktop installed and running
- [ ] Git repository for CI/CD (optional)
- [ ] Snowflake account and credentials
- [ ] Kaggle API key

## 🎯 Choose Your Path

### Path 1: Local Testing (5 minutes)

Best for: Development and testing

```powershell
# 1. Configure credentials
cp .env.example .env
# Edit .env with your credentials

# 2. Start Airflow
docker-compose up -d

# 3. Access UI
# http://localhost:8080
# Username: airflow / Password: airflow

# 4. Trigger DAG manually
# In UI: Toggle crypto_etl_pipeline ON, then click "Trigger DAG"
```

### Path 2: AWS ECS Fargate (30 minutes)

Best for: Production deployment, cost-effective

```powershell
# Run automated deployment
.\deploy-aws.ps1
# Choose option 2

# Or manual steps:
# 1. Build and push image
aws ecr create-repository --repository-name crypto-etl-pipeline
docker build -t crypto-etl-pipeline .
# ... (see AWS_DEPLOYMENT.md)

# 2. Create ECS cluster
aws ecs create-cluster --cluster-name crypto-etl-cluster

# 3. Deploy service
# (see AWS_DEPLOYMENT.md for full commands)
```

### Path 3: AWS MWAA (45 minutes)

Best for: Managed solution, zero maintenance

```powershell
# Run automated setup
.\deploy-aws.ps1
# Choose option 3

# Or manual steps:
# 1. Create S3 bucket
aws s3 mb s3://crypto-etl-dags-bucket

# 2. Upload DAGs
aws s3 sync ./dags s3://crypto-etl-dags-bucket/dags/

# 3. Create MWAA environment
# (see AWS_DEPLOYMENT.md for full commands)
```

## 📋 Deployment Checklist

### Before Deployment

- [ ] Update `.env` with production credentials
- [ ] Test pipeline locally with `docker-compose`
- [ ] Verify Snowflake connectivity
- [ ] Check Kaggle API rate limits
- [ ] Review AWS service quotas

### During Deployment

- [ ] Build Docker image successfully
- [ ] Push image to ECR
- [ ] Create AWS resources (cluster, service, etc.)
- [ ] Configure secrets in AWS Secrets Manager
- [ ] Set up CloudWatch logging
- [ ] Configure VPC and security groups

### After Deployment

- [ ] Verify Airflow UI accessible
- [ ] Trigger test DAG run
- [ ] Check all tasks complete successfully
- [ ] Verify data in Snowflake
- [ ] Set up monitoring alerts
- [ ] Document deployment details

## 🔧 Common Commands

### Docker

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f airflow-scheduler

# Stop services
docker-compose down

# Rebuild images
docker-compose build --no-cache
```

### AWS ECS

```bash
# Check service status
aws ecs describe-services --cluster crypto-etl-cluster --services airflow-service

# View running tasks
aws ecs list-tasks --cluster crypto-etl-cluster

# Force new deployment
aws ecs update-service --cluster crypto-etl-cluster --service airflow-service --force-new-deployment

# View logs
aws logs tail /ecs/crypto-etl --follow
```

### AWS MWAA

```bash
# Get environment details
aws mwaa get-environment --name crypto-etl-environment

# Update environment
aws mwaa update-environment --name crypto-etl-environment ...

# Access Airflow UI
aws mwaa create-web-login-token --name crypto-etl-environment
```

### Airflow

```bash
# List DAGs
docker-compose exec airflow-scheduler airflow dags list

# Trigger DAG manually
docker-compose exec airflow-scheduler airflow dags trigger crypto_etl_pipeline

# View task logs
docker-compose exec airflow-scheduler airflow tasks logs crypto_etl_pipeline extract_top100_cryptos 2025-01-01
```

## 🐛 Troubleshooting

### Issue: Docker build fails

```bash
# Clear Docker cache
docker system prune -a

# Rebuild from scratch
docker-compose build --no-cache
```

### Issue: Airflow UI not accessible

```bash
# Check if services are running
docker-compose ps

# Restart services
docker-compose restart

# Check logs
docker-compose logs airflow-webserver
```

### Issue: Task failures in Airflow

1. Check task logs in Airflow UI
2. Verify environment variables in `.env`
3. Test connection to Snowflake
4. Check API rate limits (CoinGecko, Kaggle)

### Issue: AWS deployment fails

```bash
# Check AWS credentials
aws sts get-caller-identity

# Verify IAM permissions
aws iam get-user

# Check service logs
aws logs tail /ecs/crypto-etl --follow
```

## 📊 Monitoring Dashboard

Access these URLs after deployment:

- **Airflow UI**: `http://localhost:8080` (local) or `http://<load-balancer-dns>:8080` (AWS)
- **AWS Console**: https://console.aws.amazon.com/ecs/
- **CloudWatch Logs**: https://console.aws.amazon.com/cloudwatch/
- **MWAA Environment**: https://console.aws.amazon.com/mwaa/

## 💰 Cost Tracking

Monitor your AWS costs:

```bash
# Get current month costs
aws ce get-cost-and-usage \
  --time-period Start=2025-01-01,End=2025-01-31 \
  --granularity MONTHLY \
  --metrics UnblendedCost \
  --group-by Type=SERVICE
```

Set up billing alerts in AWS Budgets.

## 🔐 Security Best Practices

1. **Never commit credentials** to Git
2. **Use AWS Secrets Manager** for production secrets
3. **Enable MFA** on AWS account
4. **Use IAM roles** instead of access keys
5. **Rotate credentials** regularly
6. **Enable CloudTrail** for audit logging

## 📞 Support

- **Documentation**: See `AWS_DEPLOYMENT.md` for detailed guide
- **Logs**: Check Airflow UI or CloudWatch Logs
- **Issues**: Open GitHub issue or contact support

## ✅ Success Checklist

Your deployment is successful when:

- [ ] Airflow UI accessible and responsive
- [ ] DAG appears in DAGs list
- [ ] All tasks turn green after manual trigger
- [ ] Data appears in Snowflake
- [ ] Scheduled runs work automatically
- [ ] CloudWatch logs show activity
- [ ] No error alerts in monitoring

## 🎉 Next Steps

After successful deployment:

1. Set up **monitoring alerts** (CloudWatch Alarms)
2. Configure **email notifications** for failures
3. Implement **CI/CD pipeline** (GitHub Actions)
4. Add **data quality checks**
5. Optimize **costs** (Fargate Spot, scaling)
6. Document **runbooks** for your team
7. Set up **backup strategy**

---

Need help? Check `AWS_DEPLOYMENT.md` for detailed instructions!
