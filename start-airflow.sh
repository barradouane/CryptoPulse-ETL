#!/bin/bash
# Quick start script for local Airflow testing

set -e

echo "🚀 Starting Crypto ETL Pipeline with Airflow..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "⚠️  Please update .env with your credentials before continuing."
    exit 1
fi

# Create required directories
echo "📁 Creating directories..."
mkdir -p dags logs plugins data

# Set Airflow UID
export AIRFLOW_UID=$(id -u)

# Initialize Airflow database
echo "🔧 Initializing Airflow database..."
docker-compose up airflow-init

# Start Airflow services
echo "🎯 Starting Airflow services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check service status
docker-compose ps

echo ""
echo "✅ Airflow is running!"
echo ""
echo "📊 Access Airflow UI at: http://localhost:8080"
echo "   Username: airflow"
echo "   Password: airflow"
echo ""
echo "🛠️  Useful commands:"
echo "   - View logs: docker-compose logs -f"
echo "   - Stop services: docker-compose down"
echo "   - Restart services: docker-compose restart"
echo ""
