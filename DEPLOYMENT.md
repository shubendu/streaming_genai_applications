# Deployment Guide

## 📋 Table of Contents

- [Overview](#overview)
- [Environment Setup](#environment-setup)
- [Local Development](#local-development)
- [Production Deployment](#production-deployment)
- [Docker Deployment](#docker-deployment)
- [Cloud Platform Deployment](#cloud-platform-deployment)
- [Load Balancing & Scaling](#load-balancing--scaling)
- [Monitoring & Logging](#monitoring--logging)
- [Security Hardening](#security-hardening)
- [Backup & Recovery](#backup--recovery)
- [Performance Optimization](#performance-optimization)

## 🎯 Overview

This document provides comprehensive deployment instructions for the AI Streaming Chat Application across different environments, from local development to enterprise production deployments.

### Deployment Environments

| Environment | Purpose | Configuration | Monitoring |
|-------------|---------|---------------|------------|
| Development | Local testing | Single process, debug mode | Console logs |
| Staging | Pre-production testing | Multi-process, staging config | Basic monitoring |
| Production | Live system | Load balanced, optimized | Full monitoring |

## 🛠️ Environment Setup

### Prerequisites Checklist

- [ ] Python 3.8+ installed
- [ ] Git access to repository
- [ ] OpenAI API key
- [ ] Domain name (for production)
- [ ] SSL certificate (for production)
- [ ] Reverse proxy setup (for production)

### Required Dependencies

Create `requirements.txt`:
```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-dotenv==1.0.0
openai==1.3.0
jinja2==3.1.2
python-multipart==0.0.6
```

### Environment Variables

Create environment-specific `.env` files:

#### `.env.development`
```env
ENVIRONMENT=development
OPENAI_API_KEY=your_dev_api_key
DEBUG=true
LOG_LEVEL=debug
HOST=127.0.0.1
PORT=8000
```

#### `.env.staging`
```env
ENVIRONMENT=staging
OPENAI_API_KEY=your_staging_api_key
DEBUG=false
LOG_LEVEL=info
HOST=0.0.0.0
PORT=8000
WORKERS=2
```

#### `.env.production`
```env
ENVIRONMENT=production
OPENAI_API_KEY=your_prod_api_key
DEBUG=false
LOG_LEVEL=warning
HOST=0.0.0.0
PORT=8000
WORKERS=4
MAX_REQUESTS=1000
MAX_REQUESTS_JITTER=50
```

## 🏠 Local Development

### Setup Instructions

```bash
# 1. Clone repository
git clone <repository-url>
cd "STREAMING APP"

# 2. Create virtual environment
python -m venv env
source env/bin/activate  # Linux/Mac
# env\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup environment
cp .env.development .env
# Edit .env with your OpenAI API key

# 5. Run development server
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### Development Server Options

```bash
# Basic development server
uvicorn main:app --reload

# With custom host/port
uvicorn main:app --reload --host 0.0.0.0 --port 8080

# With debug logging
uvicorn main:app --reload --log-level debug

# With auto-reload on file changes
uvicorn main:app --reload --reload-dir . --reload-include "*.py"
```

### Development Workflow

```bash
# Start development server
make dev  # or uvicorn main:app --reload

# Run in background
nohup uvicorn main:app --reload > dev.log 2>&1 &

# Monitor logs
tail -f dev.log

# Stop development server
pkill -f uvicorn
```

## 🚀 Production Deployment

### Server Requirements

#### Minimum Requirements
- **CPU**: 1 vCPU
- **RAM**: 1GB
- **Storage**: 10GB SSD
- **Bandwidth**: 100 Mbps

#### Recommended for Production
- **CPU**: 2+ vCPUs
- **RAM**: 4GB+
- **Storage**: 50GB SSD
- **Bandwidth**: 1 Gbps
- **Load Balancer**: Yes

### Production Setup

#### 1. System Preparation

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3.10 python3.10-venv python3-pip nginx certbot -y

# Create application user
sudo useradd -m -s /bin/bash appuser
sudo su - appuser
```

#### 2. Application Deployment

```bash
# Clone application
git clone <repository-url> /home/appuser/ai-chat-app
cd /home/appuser/ai-chat-app

# Setup virtual environment
python3 -m venv env
source env/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup production environment
cp .env.production .env
# Configure with production API key
```

#### 3. Systemd Service

Create `/etc/systemd/system/ai-chat-app.service`:

```ini
[Unit]
Description=AI Chat Application
After=network.target

[Service]
Type=exec
User=appuser
Group=appuser
WorkingDirectory=/home/appuser/ai-chat-app
Environment=PATH=/home/appuser/ai-chat-app/env/bin
ExecStart=/home/appuser/ai-chat-app/env/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
ExecReload=/bin/kill -HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable ai-chat-app
sudo systemctl start ai-chat-app

# Check status
sudo systemctl status ai-chat-app
```

#### 4. Nginx Reverse Proxy

Create `/etc/nginx/sites-available/ai-chat-app`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains";

    # Main application
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";

        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Static files (if served separately)
    location /static/ {
        alias /home/appuser/ai-chat-app/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Health check endpoint
    location /health {
        access_log off;
        return 200 "healthy\n";
    }
}
```

```bash
# Enable site and restart nginx
sudo ln -s /etc/nginx/sites-available/ai-chat-app /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 5. SSL Certificate

```bash
# Install SSL certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

## 🐳 Docker Deployment

### Dockerfile

```dockerfile
# Use Python 3.10 slim image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  ai-chat-app:
    build: .
    container_name: ai-chat-app
    restart: unless-stopped
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ENVIRONMENT=production
    volumes:
      - ./logs:/app/logs
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  nginx:
    image: nginx:alpine
    container_name: ai-chat-nginx
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - ai-chat-app
```

### Docker Commands

```bash
# Build and run with Docker Compose
docker-compose up -d

# Build custom image
docker build -t ai-chat-app .

# Run container
docker run -d \
  --name ai-chat-app \
  -p 8000:8000 \
  -e OPENAI_API_KEY=your_api_key \
  ai-chat-app

# View logs
docker logs -f ai-chat-app

# Update deployment
docker-compose pull
docker-compose up -d

# Scale application
docker-compose up -d --scale ai-chat-app=3
```

## ☁️ Cloud Platform Deployment

### AWS Deployment

#### ECS (Elastic Container Service)

1. **Create Task Definition**:
```json
{
  "family": "ai-chat-app",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "ai-chat-app",
      "image": "your-ecr-repo/ai-chat-app:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "OPENAI_API_KEY",
          "value": "your-api-key"
        }
      ]
    }
  ]
}
```

2. **Create Service**:
```bash
aws ecs create-service \
  --cluster ai-chat-cluster \
  --service-name ai-chat-service \
  --task-definition ai-chat-app \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
```

#### Lambda Deployment (using Mangum)

```python
# lambda_handler.py
from mangum import Mangum
from main import app

handler = Mangum(app)
```

### Google Cloud Platform

#### Cloud Run

```bash
# Build and deploy
gcloud builds submit --tag gcr.io/PROJECT_ID/ai-chat-app
gcloud run deploy --image gcr.io/PROJECT_ID/ai-chat-app --platform managed
```

#### App Engine

Create `app.yaml`:
```yaml
runtime: python310

env_variables:
  OPENAI_API_KEY: "your-api-key"

instance_class: F2

automatic_scaling:
  min_instances: 1
  max_instances: 10
```

```bash
gcloud app deploy
```

### Azure Deployment

#### Container Instances

```bash
az container create \
  --resource-group ai-chat-rg \
  --name ai-chat-app \
  --image ai-chat-app:latest \
  --cpu 1 \
  --memory 1 \
  --environment-variables OPENAI_API_KEY=your-api-key \
  --ports 8000
```

## ⚖️ Load Balancing & Scaling

### Horizontal Scaling

#### Application Level

```python
# main.py - Add to support multiple workers
import os
import multiprocessing

workers = int(os.getenv('WORKERS', multiprocessing.cpu_count()))
```

#### Infrastructure Level

```bash
# Run multiple instances
uvicorn main:app --host 0.0.0.0 --port 8001 &
uvicorn main:app --host 0.0.0.0 --port 8002 &
uvicorn main:app --host 0.0.0.0 --port 8003 &
```

### Load Balancer Configuration

#### Nginx Load Balancing

```nginx
upstream ai_chat_backend {
    least_conn;
    server 127.0.0.1:8001 weight=1 max_fails=3 fail_timeout=30s;
    server 127.0.0.1:8002 weight=1 max_fails=3 fail_timeout=30s;
    server 127.0.0.1:8003 weight=1 max_fails=3 fail_timeout=30s;
}

server {
    listen 80;

    location / {
        proxy_pass http://ai_chat_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### HAProxy Configuration

```
global
    daemon

defaults
    mode http
    timeout connect 5000ms
    timeout client 50000ms
    timeout server 50000ms

frontend ai_chat_frontend
    bind *:80
    default_backend ai_chat_backend

backend ai_chat_backend
    balance roundrobin
    server app1 127.0.0.1:8001 check
    server app2 127.0.0.1:8002 check
    server app3 127.0.0.1:8003 check
```

### Auto-scaling

#### Kubernetes HPA

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: ai-chat-app-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: ai-chat-app
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

## 📊 Monitoring & Logging

### Application Metrics

```python
# metrics.py
import time
import psutil
from fastapi import Request

class MetricsMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            start_time = time.time()

            # Process request
            await self.app(scope, receive, send)

            # Log metrics
            process_time = time.time() - start_time
            memory_usage = psutil.virtual_memory().percent
            cpu_usage = psutil.cpu_percent()

            print(f"Request processed in {process_time:.2f}s, "
                  f"Memory: {memory_usage}%, CPU: {cpu_usage}%")
```

### Logging Configuration

```python
# logging_config.py
import logging
import sys
from datetime import datetime

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('app.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

    # Create custom logger
    logger = logging.getLogger("ai_chat_app")
    return logger
```

### Health Checks

```python
# health.py
from fastapi import APIRouter
import psutil
import asyncio

router = APIRouter()

@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "memory_usage": psutil.virtual_memory().percent,
        "cpu_usage": psutil.cpu_percent(),
        "disk_usage": psutil.disk_usage('/').percent
    }

@router.get("/ready")
async def readiness_check():
    # Check dependencies
    try:
        # Test OpenAI connection
        client = AsyncOpenAI()
        await client.models.list()
        return {"status": "ready"}
    except Exception as e:
        return {"status": "not ready", "error": str(e)}
```

### Monitoring Stack

#### Prometheus + Grafana

```yaml
# docker-compose.monitoring.yml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
```

## 🔒 Security Hardening

### Environment Security

```bash
# Firewall configuration
sudo ufw enable
sudo ufw allow ssh
sudo ufw allow 80
sudo ufw allow 443
sudo ufw deny 8000  # Block direct access to app

# System hardening
sudo apt install fail2ban
sudo systemctl enable fail2ban
```

### Application Security

```python
# security.py
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

# Add security middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["your-domain.com", "*.your-domain.com"]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

### API Key Security

```python
# secure_config.py
import os
from cryptography.fernet import Fernet

def encrypt_api_key(api_key: str) -> str:
    key = Fernet.generate_key()
    f = Fernet(key)
    encrypted = f.encrypt(api_key.encode())
    return encrypted

def decrypt_api_key(encrypted_key: bytes, key: bytes) -> str:
    f = Fernet(key)
    decrypted = f.decrypt(encrypted_key)
    return decrypted.decode()
```

## 💾 Backup & Recovery

### Application Backup

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backup/ai-chat-app"
APP_DIR="/home/appuser/ai-chat-app"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup application files
tar -czf $BACKUP_DIR/app_backup_$DATE.tar.gz -C $APP_DIR .

# Backup logs
tar -czf $BACKUP_DIR/logs_backup_$DATE.tar.gz /var/log/ai-chat-app/

# Cleanup old backups (keep 7 days)
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
```

### Disaster Recovery

```bash
#!/bin/bash
# restore.sh

BACKUP_FILE=$1
APP_DIR="/home/appuser/ai-chat-app"

if [ -z "$BACKUP_FILE" ]; then
    echo "Usage: $0 <backup_file>"
    exit 1
fi

# Stop application
sudo systemctl stop ai-chat-app

# Restore files
tar -xzf $BACKUP_FILE -C $APP_DIR

# Restart application
sudo systemctl start ai-chat-app

echo "Restore completed"
```

## ⚡ Performance Optimization

### Application Optimization

```python
# performance.py
import asyncio
from functools import lru_cache

# Cache expensive operations
@lru_cache(maxsize=100)
def get_model_config(model_name: str):
    # Expensive model configuration lookup
    return model_config

# Connection pooling
class OpenAIPool:
    def __init__(self, max_connections=10):
        self.semaphore = asyncio.Semaphore(max_connections)

    async def request(self, *args, **kwargs):
        async with self.semaphore:
            return await client.chat.completions.create(*args, **kwargs)
```

### Database Optimization

```python
# If using database in future
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)
```

### Caching Strategy

```python
# caching.py
import redis
import json
from functools import wraps

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cache_response(expiration=300):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Create cache key
            cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"

            # Try to get from cache
            cached = redis_client.get(cache_key)
            if cached:
                return json.loads(cached)

            # Execute function
            result = await func(*args, **kwargs)

            # Cache result
            redis_client.setex(cache_key, expiration, json.dumps(result))

            return result
        return wrapper
    return decorator
```

---

**Last Updated**: September 2025
**Deployment Guide Version**: 1.0.0
**Supported Platforms**: Linux, Docker, AWS, GCP, Azure