# Troubleshooting Guide for My Personal Agents

## 🔍 Common Issues and Solutions

### Issue 1: Script Directory Error
**Error**: `❌ Please run this script from docker/ directory`
**Solution**: Run from the correct directory
```bash
# From project root
./scripts/docker-dev.sh

# Or from any directory
./docker/scripts/docker-dev.sh
```

### Issue 2: Frontend Build Failure
**Error**: `target frontend: failed to solve: process "/bin/sh -c npm ci" did not complete successfully`
**Causes**: 
- Package.json syntax errors
- Node version incompatibility
- Network connectivity issues
- NPM cache corruption

**Solutions**:
```bash
# 1. Check package.json validity
cd frontend && npm run lint

# 2. Clean install
cd frontend && rm -rf node_modules package-lock.json
npm install

# 3. Try different Node version
docker run --rm -v $(pwd):/app -w /app node:18 npm ci

# 4. Rebuild frontend
docker-compose up --build --force-recreate frontend
```

### Issue 3: Backend Import Errors
**Error**: `Import "fastapi" could not be resolved`
**Causes**:
- Missing __init__.py files
- Python path issues
- Dependencies not installed

**Solutions**:
```bash
# 1. Initialize Python packages
./scripts/init-python.sh

# 2. Rebuild backend
docker-compose up --build --force-recreate backend

# 3. Check Python requirements
docker-compose exec backend pip list | grep fastapi
```

### Issue 4: Service Not Responding
**Error**: `❌ Backend API is not responding`
**Causes**:
- Port conflicts
- Service startup failure
- Network issues

**Solutions**:
```bash
# 1. Check port conflicts
lsof -i :8000
lsof -i :3000
lsof -i :8001

# 2. Check service logs
docker-compose logs backend
docker-compose logs frontend
docker-compose logs chromadb

# 3. Check service status
docker-compose ps

# 4. Restart specific service
docker-compose restart backend
```

### Issue 5: ChromaDB Connection
**Error**: `❌ ChromaDB is not responding`
**Causes**:
- ChromaDB service not starting
- Volume mounting issues
- Network connectivity

**Solutions**:
```bash
# 1. Check ChromaDB logs
docker-compose logs chromadb

# 2. Check ChromaDB container
docker-compose ps | grep chromadb

# 3. Manual ChromaDB test
curl -f http://localhost:8001/api/v1/heartbeat

# 4. Restart ChromaDB
docker-compose restart chromadb
```

### Issue 6: LM Studio Integration
**Error**: LM Studio not detected
**Causes**:
- LM Studio not running
- Wrong port or URL
- Network connectivity

**Solutions**:
```bash
# 1. Check LM Studio directly
curl -f http://localhost:1234/v1/models

# 2. Check if LM Studio is running
ps aux | grep lmstudio

# 3. Start LM Studio
# On Mac:
open -a LM Studio
# On Windows:
start lmstudio
# On Linux:
lmstudio

# 4. Check different port
curl -f http://localhost:1234/v1/models
curl -f http://localhost:1235/v1/models
```

## 🔧 Advanced Troubleshooting

### Clean Start
```bash
# Stop all services
docker-compose down

# Remove volumes and networks
docker system prune -f

# Start fresh
docker-compose up --build
```

### Check Logs in Detail
```bash
# Follow backend logs
docker-compose logs -f backend

# Check last 50 lines
docker-compose logs --tail=50 backend

# Check all services
docker-compose logs
```

### Port Testing
```bash
# Test individual ports
curl -v http://localhost:8000/health
curl -v http://localhost:3000
curl -v http://localhost:8001/api/v1/heartbeat
```

### Environment Debugging
```bash
# Check environment variables
docker-compose exec backend env | grep -E "(LMSTUDIO|PERPLEXITY|DEFAULT_)"

# Check Python path
docker-compose exec backend python -c "import sys; print(sys.path)"

# Check Node version
docker-compose exec frontend node --version
```

## 🆘 Emergency Procedures

### Reset Everything
```bash
# Complete reset
docker-compose down -v
docker system prune -f
docker volume rm $(docker volume ls -q)
docker-compose up --build
```

### Manual Setup
If Docker fails, try manual setup:

**Backend**:
```bash
cd backend
python -m pip install -r requirements.txt
python main.py
```

**Frontend**:
```bash
cd frontend
npm install
npm run dev
```

**ChromaDB**:
```bash
docker run -p 8001:8000 chromadb/chroma:latest
```

## 📞 Getting Help

1. Check all logs: `docker-compose logs`
2. Use debug script: `./scripts/debug-docker.sh`
3. Test LLM: `./scripts/test-llm.sh`
4. Rebuild services: `docker-compose up --build --force-recreate`
5. Full reset: `docker-compose down -v && docker system prune -f`

## 📚 Documentation
- [FastAPI Docs](http://localhost:8000/docs)
- [ChromaDB Docs](https://docs.trychroma.com/)
- [React Docs](https://react.dev/)
- [Tailwind Docs](https://tailwindcss.com/)