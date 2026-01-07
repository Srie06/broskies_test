"""
Infrastructure Configuration for V2 Production Repository Validator
Redis, Celery, and RabbitMQ setup for distributed task management
"""

import os
from celery import Celery
import redis
from kombu import Queue

# Environment Configuration
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
RABBITMQ_URL = os.getenv('RABBITMQ_URL', 'pyamqp://guest@localhost//')
CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', REDIS_URL)

# Redis Configuration
class RedisConfig:
    """Redis configuration for state management"""
    
    @staticmethod
    def get_redis_client():
        """Get configured Redis client"""
        return redis.from_url(
            REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
            retry_on_timeout=True,
            health_check_interval=30
        )
    
    @staticmethod
    def get_redis_pool():
        """Get Redis connection pool for high-performance applications"""
        return redis.ConnectionPool.from_url(
            REDIS_URL,
            max_connections=20,
            retry_on_timeout=True,
            socket_connect_timeout=5,
            socket_timeout=5
        )

# Celery Configuration
class CeleryConfig:
    """Celery configuration for distributed task processing"""
    
    # Broker settings
    broker_url = RABBITMQ_URL
    result_backend = CELERY_RESULT_BACKEND
    
    # Task settings
    task_serializer = 'json'
    accept_content = ['json']
    result_serializer = 'json'
    timezone = 'UTC'
    enable_utc = True
    
    # Task routing
    task_routes = {
        'V2_scoring_test.validate_repository_task': {'queue': 'repository_validation'},
        'V2_scoring_test.batch_validate_repositories': {'queue': 'batch_processing'},
    }
    
    # Queue configuration
    task_default_queue = 'default'
    task_queues = (
        Queue('default', routing_key='default'),
        Queue('repository_validation', routing_key='repository_validation'),
        Queue('batch_processing', routing_key='batch_processing'),
        Queue('priority_scans', routing_key='priority_scans'),
    )
    
    # Worker settings
    worker_prefetch_multiplier = 1
    task_acks_late = True
    worker_max_tasks_per_child = 1000
    
    # Task execution settings
    task_soft_time_limit = 300  # 5 minutes
    task_time_limit = 600       # 10 minutes
    task_reject_on_worker_lost = True
    
    # Result settings
    result_expires = 3600  # 1 hour
    result_persistent = True
    
    # Monitoring
    worker_send_task_events = True
    task_send_sent_event = True

# Initialize Celery app
def create_celery_app():
    """Create and configure Celery application"""
    app = Celery('repository_validator')
    app.config_from_object(CeleryConfig)
    
    # Add periodic tasks if needed
    app.conf.beat_schedule = {
        'cleanup-expired-scans': {
            'task': 'V2_scoring_test.cleanup_expired_scans',
            'schedule': 3600.0,  # Every hour
        },
    }
    
    return app

# Docker Compose Configuration
DOCKER_COMPOSE_CONFIG = """
version: '3.8'

services:
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 3

  rabbitmq:
    image: rabbitmq:3-management-alpine
    ports:
      - "5672:5672"
      - "15672:15672"
    environment:
      RABBITMQ_DEFAULT_USER: guest
      RABBITMQ_DEFAULT_PASS: guest
    volumes:
      - rabbitmq_data:/var/lib/rabbitmq
    healthcheck:
      test: ["CMD", "rabbitmqctl", "status"]
      interval: 10s
      timeout: 5s
      retries: 3

  repository-validator:
    build: .
    depends_on:
      - redis
      - rabbitmq
    environment:
      - REDIS_URL=redis://redis:6379/0
      - RABBITMQ_URL=pyamqp://guest:guest@rabbitmq:5672//
      - GITHUB_TOKEN=${GITHUB_TOKEN}
    volumes:
      - ./backend:/app
    command: python -m celery worker -A V2_scoring_test.celery_app --loglevel=info

  celery-beat:
    build: .
    depends_on:
      - redis
      - rabbitmq
    environment:
      - REDIS_URL=redis://redis:6379/0
      - RABBITMQ_URL=pyamqp://guest:guest@rabbitmq:5672//
    volumes:
      - ./backend:/app
    command: python -m celery beat -A V2_scoring_test.celery_app --loglevel=info

  flower:
    build: .
    depends_on:
      - redis
      - rabbitmq
    ports:
      - "5555:5555"
    environment:
      - REDIS_URL=redis://redis:6379/0
      - RABBITMQ_URL=pyamqp://guest:guest@rabbitmq:5672//
    volumes:
      - ./backend:/app
    command: python -m celery flower -A V2_scoring_test.celery_app --port=5555

volumes:
  redis_data:
  rabbitmq_data:
"""

# Kubernetes Configuration
KUBERNETES_CONFIG = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: repository-validator
spec:
  replicas: 3
  selector:
    matchLabels:
      app: repository-validator
  template:
    metadata:
      labels:
        app: repository-validator
    spec:
      containers:
      - name: validator
        image: repository-validator:v2
        env:
        - name: REDIS_URL
          value: "redis://redis-service:6379/0"
        - name: RABBITMQ_URL
          value: "pyamqp://guest:guest@rabbitmq-service:5672//"
        - name: GITHUB_TOKEN
          valueFrom:
            secretKeyRef:
              name: github-secret
              key: token
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
---
apiVersion: v1
kind: Service
metadata:
  name: redis-service
spec:
  selector:
    app: redis
  ports:
  - port: 6379
    targetPort: 6379
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: redis
spec:
  replicas: 1
  selector:
    matchLabels:
      app: redis
  template:
    metadata:
      labels:
        app: redis
    spec:
      containers:
      - name: redis
        image: redis:7-alpine
        ports:
        - containerPort: 6379
        volumeMounts:
        - name: redis-storage
          mountPath: /data
      volumes:
      - name: redis-storage
        persistentVolumeClaim:
          claimName: redis-pvc
"""

# Requirements for V2 system
REQUIREMENTS_V2 = """
# V2 Production Repository Validator Requirements

# Core dependencies
aiohttp>=3.8.0
redis>=4.5.0
celery>=5.2.0
kombu>=5.2.0

# AST Analysis
ast>=3.9.0
esprima>=4.0.1  # JavaScript AST parsing

# Message Queue
amqp>=5.1.0
billiard>=3.6.0

# Monitoring
flower>=1.2.0

# Data processing
statistics>=1.0.3.5
hashlib>=20081119

# Development dependencies
pytest>=7.0.0
pytest-asyncio>=0.21.0
pytest-redis>=3.0.0
pytest-celery>=0.0.0

# Production dependencies
gunicorn>=20.1.0
uvicorn>=0.20.0
"""

def setup_infrastructure():
    """Setup infrastructure components"""
    print("Setting up V2 Production Infrastructure...")
    
    # Create docker-compose.yml
    with open('docker-compose.yml', 'w') as f:
        f.write(DOCKER_COMPOSE_CONFIG)
    
    # Create kubernetes config
    with open('k8s-deployment.yml', 'w') as f:
        f.write(KUBERNETES_CONFIG)
    
    # Create requirements file
    with open('requirements-v2.txt', 'w') as f:
        f.write(REQUIREMENTS_V2)
    
    print("✅ Infrastructure configuration files created:")
    print("  - docker-compose.yml")
    print("  - k8s-deployment.yml") 
    print("  - requirements-v2.txt")
    print("\nTo start the infrastructure:")
    print("  docker-compose up -d")
    print("\nTo start a Celery worker:")
    print("  celery -A V2_scoring_test.celery_app worker --loglevel=info")
    print("\nTo start Celery beat (scheduler):")
    print("  celery -A V2_scoring_test.celery_app beat --loglevel=info")
    print("\nTo monitor with Flower:")
    print("  celery -A V2_scoring_test.celery_app flower")

if __name__ == "__main__":
    setup_infrastructure()