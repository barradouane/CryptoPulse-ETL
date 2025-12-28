# Quick Start: Deploy to AWS with Airflow

echo "🚀 Crypto ETL Pipeline - AWS Deployment"
echo ""

# Check prerequisites
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

if (!(Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Docker not found. Please install Docker Desktop." -ForegroundColor Red
    exit 1
}

if (!(Get-Command aws -ErrorAction SilentlyContinue)) {
    Write-Host "❌ AWS CLI not found. Please install AWS CLI." -ForegroundColor Red
    exit 1
}

# Check .env file
if (!(Test-Path .env)) {
    Write-Host "⚠️  .env file not found. Creating from .env.example..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "⚠️  Please update .env with your credentials." -ForegroundColor Yellow
    exit 1
}

Write-Host "✅ Prerequisites check passed" -ForegroundColor Green
Write-Host ""

# Create directories
Write-Host "📁 Creating required directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path dags, logs, plugins, data | Out-Null

# Load environment variables
Get-Content .env | ForEach-Object {
    if ($_ -match '^([^=]+)=(.*)$') {
        [System.Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process')
    }
}

Write-Host "✅ Directories created" -ForegroundColor Green
Write-Host ""

# Display deployment options
Write-Host "Choose deployment option:" -ForegroundColor Cyan
Write-Host "1. Local testing with Docker Compose"
Write-Host "2. Deploy to AWS ECS Fargate"
Write-Host "3. Deploy to AWS MWAA (Managed Airflow)"
Write-Host ""

$choice = Read-Host "Enter choice (1-3)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "🐳 Starting local Airflow with Docker Compose..." -ForegroundColor Yellow
        
        $env:AIRFLOW_UID = 50000
        docker-compose up -d
        
        Write-Host ""
        Write-Host "✅ Airflow started successfully!" -ForegroundColor Green
        Write-Host "📊 Access UI at: http://localhost:8080" -ForegroundColor Cyan
        Write-Host "   Username: airflow" -ForegroundColor Gray
        Write-Host "   Password: airflow" -ForegroundColor Gray
        Write-Host ""
        Write-Host "View logs: docker-compose logs -f" -ForegroundColor Gray
    }
    
    "2" {
        Write-Host ""
        Write-Host "🚀 Deploying to AWS ECS Fargate..." -ForegroundColor Yellow
        
        # Get AWS account ID
        $accountId = (aws sts get-caller-identity --query Account --output text)
        $region = "us-east-1"
        
        Write-Host "AWS Account: $accountId" -ForegroundColor Gray
        Write-Host "Region: $region" -ForegroundColor Gray
        Write-Host ""
        
        # Create ECR repository
        Write-Host "Creating ECR repository..." -ForegroundColor Yellow
        aws ecr create-repository --repository-name crypto-etl-pipeline --region $region 2>$null
        
        # Build and push Docker image
        Write-Host "Building Docker image..." -ForegroundColor Yellow
        docker build -t crypto-etl-pipeline .
        
        Write-Host "Logging into ECR..." -ForegroundColor Yellow
        aws ecr get-login-password --region $region | docker login --username AWS --password-stdin "$accountId.dkr.ecr.$region.amazonaws.com"
        
        Write-Host "Pushing image to ECR..." -ForegroundColor Yellow
        docker tag crypto-etl-pipeline:latest "$accountId.dkr.ecr.$region.amazonaws.com/crypto-etl-pipeline:latest"
        docker push "$accountId.dkr.ecr.$region.amazonaws.com/crypto-etl-pipeline:latest"
        
        Write-Host ""
        Write-Host "✅ Image pushed to ECR!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Next steps:" -ForegroundColor Cyan
        Write-Host "1. Create ECS cluster: aws ecs create-cluster --cluster-name crypto-etl-cluster"
        Write-Host "2. Register task definition (see AWS_DEPLOYMENT.md)"
        Write-Host "3. Create ECS service (see AWS_DEPLOYMENT.md)"
    }
    
    "3" {
        Write-Host ""
        Write-Host "☁️  Setting up AWS MWAA..." -ForegroundColor Yellow
        
        $bucketName = "crypto-etl-dags-$(Get-Random)"
        $region = "us-east-1"
        
        # Create S3 bucket
        Write-Host "Creating S3 bucket: $bucketName" -ForegroundColor Yellow
        aws s3 mb "s3://$bucketName" --region $region
        
        # Upload DAGs
        Write-Host "Uploading DAGs to S3..." -ForegroundColor Yellow
        aws s3 sync ./dags "s3://$bucketName/dags/"
        
        Write-Host ""
        Write-Host "✅ DAGs uploaded to S3!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Next steps:" -ForegroundColor Cyan
        Write-Host "1. Create MWAA execution role (see AWS_DEPLOYMENT.md)"
        Write-Host "2. Create MWAA environment: aws mwaa create-environment"
        Write-Host "3. Configure VPC and security groups"
        Write-Host ""
        Write-Host "S3 Bucket: $bucketName" -ForegroundColor Gray
    }
    
    default {
        Write-Host "Invalid choice" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "📚 For detailed instructions, see AWS_DEPLOYMENT.md" -ForegroundColor Cyan
Write-Host ""
