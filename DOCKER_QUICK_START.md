# 🐳 DeskFlow Docker Setup - Quick Reference

## What Was Created

### Docker Configuration Files
- **backend/Dockerfile** - Multi-stage Python FastAPI container
- **backend/.dockerignore** - Excludes unnecessary files from backend image
- **frontend/Dockerfile** - Multi-stage React + Nginx container
- **frontend/.dockerignore** - Excludes unnecessary files from frontend image
- **frontend/nginx.conf** - Nginx configuration for serving React app and proxying API
- **docker-compose.yml** - Orchestrates both services with networking and volumes
- **.env.example** - Environment variable template

### Startup Scripts
- **docker-start.sh** - Linux/Mac startup script
- **docker-start.ps1** - Windows PowerShell startup script

### Documentation
- **DOCKER_README.md** - Complete deployment guide

## 🚀 Quick Start (3 Steps)

### Step 1: Copy Environment File
```bash
cp .env.example .env
```

### Step 2: Edit JWT Secret (Important!)
```bash
# Edit .env and change DESKFLOW_JWT_SECRET to a secure random string
# On Windows: notepad .env
# On Linux/Mac: nano .env
```

### Step 3: Start Everything
```bash
# On Linux/Mac
chmod +x docker-start.sh
./docker-start.sh

# On Windows
.\docker-start.ps1

# Or manually
docker-compose up -d
```

## 📍 Access Points

- **Frontend**: http://localhost:8080
- **Backend API**: http://localhost:3000
- **API Docs**: http://localhost:3000/docs

## 🔧 Common Commands

```bash
# View logs
docker-compose logs -f

# Check status
docker-compose ps

# Restart services
docker-compose restart

# Stop services
docker-compose down

# Stop and remove data
docker-compose down -v

# Rebuild images
docker-compose build --no-cache
```

## 🏗️ Architecture Highlights

### Security Features ✅
- ✅ Non-root users in both containers
- ✅ Multi-stage builds for minimal image size
- ✅ Health checks for both services
- ✅ Resource limits configured
- ✅ Secrets via environment variables
- ✅ Proper file permissions

### Performance Features 🚀
- ✅ Layer caching optimization
- ✅ Gzip compression in nginx
- ✅ Static asset caching
- ✅ Minimal base images (Alpine/Slim)

### Reliability Features 🛡️
- ✅ Automatic restart on failure
- ✅ Health monitoring
- ✅ Persistent database storage
- ✅ Log rotation
- ✅ Graceful shutdown

## 📊 Container Details

### Backend Container
- **Base Image**: python:3.12-slim
- **User**: appuser (uid 1000)
- **Port**: 3000
- **Resources**: 1 CPU, 512MB RAM
- **Database**: SQLite (persisted in volume)

### Frontend Container
- **Base Image**: nginx:1.25-alpine
- **User**: nginx-user (uid 1001)
- **Port**: 80 (exposed as 8080)
- **Resources**: 0.5 CPU, 256MB RAM
- **Features**: React SPA + API proxy

## 🔒 Production Checklist

Before deploying to production:

1. **Change JWT Secret** in `.env`
2. **Use HTTPS** (add SSL certificates to nginx)
3. **Review CORS** settings in backend config
4. **Set up backups** for database volume
5. **Scan images** for vulnerabilities
6. **Configure firewall** rules
7. **Set up monitoring** and alerting
8. **Review resource limits** in docker-compose.yml

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Check what's using the port
netstat -ano | findstr :8080
netstat -ano | findstr :3000

# Change ports in docker-compose.yml
```

### Container Won't Start
```bash
# Check logs
docker-compose logs backend
docker-compose logs frontend

# Check health status
docker-compose ps
```

### Permission Errors
```bash
# On Linux/Mac, make scripts executable
chmod +x docker-start.sh
```

### Database Issues
```bash
# Reset database
docker-compose down -v
docker-compose up -d
```

## 📦 Image Sizes (Optimized)

- Backend: ~150MB (Python slim + dependencies)
- Frontend: ~25MB (Nginx Alpine + static assets)
- Total: ~175MB

## 🔄 Update Workflow

```bash
# 1. Pull latest code
git pull

# 2. Rebuild images
docker-compose build --no-cache

# 3. Restart services
docker-compose down
docker-compose up -d

# 4. Verify health
docker-compose ps
docker-compose logs -f
```

## 📞 Need Help?

1. Read [DOCKER_README.md](./DOCKER_README.md) for detailed documentation
2. Check logs: `docker-compose logs -f`
3. Verify Docker installation: `docker version` and `docker-compose version`
4. Ensure ports 3000 and 8080 are available

---

**Note**: This setup is production-ready but requires proper security configuration (HTTPS, secrets management, etc.) before public deployment.
