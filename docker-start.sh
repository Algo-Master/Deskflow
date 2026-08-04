#!/bin/bash
# ============================================
# DeskFlow Docker Startup Script
# ============================================

set -e

echo "🚀 Starting DeskFlow Application..."

# Check if .env exists, create from example if not
if [ ! -f .env ]; then
    echo "📝 Creating .env from .env.example..."
    cp .env.example .env
    echo "⚠️  IMPORTANT: Edit .env and set DESKFLOW_JWT_SECRET before production use!"
fi

# Stop any running containers
echo "🛑 Stopping existing containers..."
docker-compose down

# Build images
echo "🔨 Building Docker images..."
docker-compose build --no-cache

# Start services
echo "▶️  Starting services..."
docker-compose up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be healthy..."
sleep 10

# Check service status
echo ""
echo "📊 Service Status:"
docker-compose ps

echo ""
echo "✅ DeskFlow is running!"
echo ""
echo "📍 Access the application:"
echo "   Frontend: http://localhost:8080"
echo "   Backend API: http://localhost:3000"
echo "   API Docs: http://localhost:3000/docs"
echo ""
echo "📝 View logs: docker-compose logs -f"
echo "🛑 Stop services: docker-compose down"
echo "🔄 Restart: docker-compose restart"
