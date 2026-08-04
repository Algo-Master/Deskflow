# DeskFlow Docker Deployment Guide

This guide explains how to deploy DeskFlow using Docker and Docker Compose on any VM or environment.

## 📋 Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- At least 2GB RAM
- 5GB free disk space

## 🚀 Quick Start

### On Linux/Mac:
```bash
# Make the script executable
chmod +x docker-start.sh

# Run the startup script
./docker-start.sh
```

### On Windows:
```powershell
# Run the PowerShell script
.\docker-start.ps1
```

### Manual Start:
```bash
# Copy environment file
cp .env.example .env

# Edit .env and set your JWT secret
nano .env  # or use any text editor

# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f
```

## 🏗️ Architecture

The Docker setup includes:

1. **Backend Service** (Port 3000)
   - FastAPI application
   - Python 3.12 slim base image
   - Runs as non-root user (uid 1000)
   - Auto-initializes SQLite database

2. **Frontend Service** (Port 8080)
   - React + Vite application
   - Nginx 1.25 Alpine
   - Serves static files and proxies API requests
   - Runs as non-root user

3. **Network**
   - Bridge network for inter-service communication
   - Backend accessible to frontend via internal DNS

4. **Volumes**
   - Persistent storage for SQLite database

## 🔧 Configuration

### Environment Variables

Edit `.env` file to configure:

```env
# REQUIRED: Change this in production!
DESKFLOW_JWT_SECRET=your-super-secret-key-here-change-me
```

### Port Configuration

Default ports:
- Frontend: `8080` → Change in `docker-compose.yml` under `frontend.ports`
- Backend: `3000` → Change in `docker-compose.yml` under `backend.ports`

## 📊 Container Management

### View Service Status
```bash
docker-compose ps
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Restart Services
```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart backend
```

### Stop Services
```bash
docker-compose down
```

### Stop and Remove All Data
```bash
docker-compose down -v
```

## 🔍 Health Checks

Both services include health checks:

- **Backend**: Checks `/api/v1/health` endpoint every 30s
- **Frontend**: Checks nginx `/health` endpoint every 30s

View health status:
```bash
docker-compose ps
```

## 🐛 Troubleshooting

### Services Won't Start

1. Check if ports are already in use:
   ```bash
   # Linux/Mac
   lsof -i :3000
   lsof -i :8080
   
   # Windows
   netstat -ano | findstr :3000
   netstat -ano | findstr :8080
   ```

2. Check logs for errors:
   ```bash
   docker-compose logs backend
   docker-compose logs frontend
   ```

### Database Issues

1. Remove database volume and restart:
   ```bash
   docker-compose down -v
   docker-compose up -d
   ```

### Build Failures

1. Clean build cache and rebuild:
   ```bash
   docker-compose build --no-cache
   docker-compose up -d
   ```

### Permission Errors

Ensure the startup scripts are executable:
```bash
chmod +x docker-start.sh
```

## 🔒 Security Checklist

Before production deployment:

- [ ] Change `DESKFLOW_JWT_SECRET` to a strong random string
- [ ] Use HTTPS/TLS (place nginx-ssl.conf or use reverse proxy)
- [ ] Review and restrict CORS origins in backend config
- [ ] Set up firewall rules (only expose 8080, block 3000 from external)
- [ ] Enable Docker log rotation
- [ ] Scan images for vulnerabilities: `docker scan deskflow/backend:latest`
- [ ] Set up automated backups for database volume

## 📦 Backup and Restore

### Backup Database
```bash
docker run --rm \
  -v deskflow-backend-data:/data \
  -v $(pwd):/backup \
  alpine tar czf /backup/deskflow-db-backup-$(date +%Y%m%d).tar.gz -C /data .
```

### Restore Database
```bash
# Stop services
docker-compose down

# Restore from backup
docker run --rm \
  -v deskflow-backend-data:/data \
  -v $(pwd):/backup \
  alpine tar xzf /backup/deskflow-db-backup-YYYYMMDD.tar.gz -C /data

# Start services
docker-compose up -d
```

## 🔄 Updates and Maintenance

### Update Images
```bash
# Pull latest code
git pull

# Rebuild images
docker-compose build --no-cache

# Restart services
docker-compose up -d
```

### Clean Up Old Images
```bash
docker image prune -a
```

## 📈 Resource Limits

Current resource limits (adjust in `docker-compose.yml`):

**Backend:**
- CPU Limit: 1.0 core
- Memory Limit: 512 MB
- Memory Reservation: 128 MB

**Frontend:**
- CPU Limit: 0.5 core
- Memory Limit: 256 MB
- Memory Reservation: 64 MB

## 🌐 Accessing the Application

Once started, access:

- **Frontend**: http://localhost:8080
- **Backend API**: http://localhost:3000
- **API Documentation**: http://localhost:3000/docs
- **Alternative API Docs**: http://localhost:3000/redoc

## 📞 Support

For issues or questions:
1. Check logs: `docker-compose logs -f`
2. Review this documentation
3. Check Docker/Docker Compose installation
4. Verify system resources (RAM, disk space)

## 📝 File Structure

```
.
├── backend/
│   ├── Dockerfile              # Backend container definition
│   ├── .dockerignore           # Files to exclude from backend image
│   └── app/                    # FastAPI application
├── frontend/
│   ├── Dockerfile              # Frontend container definition
│   ├── .dockerignore           # Files to exclude from frontend image
│   ├── nginx.conf              # Nginx web server configuration
│   └── src/                    # React application
├── docker-compose.yml          # Service orchestration
├── .env.example                # Environment template
├── docker-start.sh             # Linux/Mac startup script
├── docker-start.ps1            # Windows startup script
└── DOCKER_README.md            # This file
```
