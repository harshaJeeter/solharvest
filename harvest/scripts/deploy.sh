#!/bin/bash
set -euo pipefail

echo "=== SOL Harvest Production Deployment ==="

# Pull latest changes
echo "[1/5] Pulling latest code..."
git pull origin main

# Build images
echo "[2/5] Building Docker images..."
docker compose -f docker-compose.yml build --no-cache

# Run migrations
echo "[3/5] Running database migrations..."
docker compose -f docker-compose.yml run --rm coordinator alembic upgrade head

# Start services
echo "[4/5] Starting services..."
docker compose -f docker-compose.yml up -d

# Health check
echo "[5/5] Running health check..."
sleep 5
if curl -sf http://localhost:8000/api/v1/health > /dev/null; then
    echo "Deployment successful! Services are healthy."
else
    echo "WARNING: Health check failed. Check logs with: docker compose logs"
    exit 1
fi
