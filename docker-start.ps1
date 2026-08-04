# ============================================
# DeskFlow Docker Startup Script (PowerShell)
# ============================================

Write-Host "🚀 Starting DeskFlow Application..." -ForegroundColor Green

# Check if .env exists, create from example if not
if (-not (Test-Path .env)) {
    Write-Host "📝 Creating .env from .env.example..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "⚠️  IMPORTANT: Edit .env and set DESKFLOW_JWT_SECRET before production use!" -ForegroundColor Red
}

# Stop any running containers
Write-Host "🛑 Stopping existing containers..." -ForegroundColor Yellow
docker-compose down

# Build images
Write-Host "🔨 Building Docker images..." -ForegroundColor Cyan
docker-compose build --no-cache

# Start services
Write-Host "▶️  Starting services..." -ForegroundColor Green
docker-compose up -d

# Wait for services to be healthy
Write-Host "⏳ Waiting for services to be healthy..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Check service status
Write-Host ""
Write-Host "📊 Service Status:" -ForegroundColor Cyan
docker-compose ps

Write-Host ""
Write-Host "✅ DeskFlow is running!" -ForegroundColor Green
Write-Host ""
Write-Host "📍 Access the application:" -ForegroundColor Cyan
Write-Host "   Frontend: http://localhost:8080"
Write-Host "   Backend API: http://localhost:3000"
Write-Host "   API Docs: http://localhost:3000/docs"
Write-Host ""
Write-Host "📝 View logs: docker-compose logs -f" -ForegroundColor Yellow
Write-Host "🛑 Stop services: docker-compose down" -ForegroundColor Yellow
Write-Host "🔄 Restart: docker-compose restart" -ForegroundColor Yellow
