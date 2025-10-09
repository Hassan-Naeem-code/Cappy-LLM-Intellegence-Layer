# 🚨 Troubleshooting Guide

Common issues and their solutions when setting up Cappy.

## 🔧 Quick Fixes

### Issue: "Docker command not found"
```bash
# Install Docker Desktop first
# Download from: https://www.docker.com/products/docker-desktop
```

### Issue: "Port already in use"
```bash
# Check what's using the ports
lsof -i :8001  # API port
lsof -i :3001  # Frontend port

# Stop conflicting services or change ports in docker-compose.yml
```

### Issue: "API returns 500 error"
```bash
# Check API logs
docker-compose logs cappy-api

# Restart the API
docker-compose restart cappy-api

# Check if Ollama is running
curl http://localhost:11434/api/tags
```

### Issue: "Frontend can't connect to API"
```bash
# 1. Verify API is running
curl http://localhost:8001/health

# 2. Check if API is healthy
docker-compose ps

# 3. Restart everything
docker-compose down
docker-compose up -d
```

### Issue: "NumPy version conflicts" (Advanced setup only)
```bash
# Fix NumPy compatibility
pip install "numpy<2.0" --force-reinstall
pip install "scikit-learn>=1.3.0" --force-reinstall
```

## 🩺 Health Checks

### Check All Services
```bash
# View running containers
docker-compose ps

# All should show "Up" status
```

### Test API Endpoints
```bash
# Health check
curl http://localhost:8001/health

# Chat test
curl -X POST http://localhost:8001/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Hello", "user_id": "test"}'
```

### Test Frontend
1. Go to http://localhost:3001
2. Should see Cappy chat interface
3. Type a message and press enter
4. Should get a response

## 🔄 Reset Everything

If things get really messed up:

```bash
# Stop everything
docker-compose down

# Remove all containers and volumes
docker-compose down -v

# Clean up Docker system
docker system prune -f

# Start fresh
docker-compose up -d

# Wait 30 seconds, then test
sleep 30
curl http://localhost:8001/health
```

## 📊 Debug Information

### Get System Info
```bash
# Docker version
docker --version

# Node version
node --version

# Check disk space
df -h

# Check memory
free -h  # Linux
vm_stat  # macOS
```

### Check Logs
```bash
# API logs
docker-compose logs cappy-api

# Ollama logs
docker-compose logs cappy-ollama

# All services logs
docker-compose logs -f
```

## 🆘 Still Having Issues?

1. **Check the [SETUP_GUIDE.md](SETUP_GUIDE.md)** for detailed setup instructions
2. **Look at the error logs** using the commands above
3. **Try the reset procedure** to start fresh
4. **Check system requirements** (Docker, Node.js versions)
5. **Verify ports aren't in use** by other applications

## 📞 Common Error Messages

### "Connection refused" or "ECONNREFUSED"
- API isn't running
- Wrong port number
- Docker services not started

**Fix:** `docker-compose restart cappy-api`

### "Module not found" (Python errors)
- Missing dependencies
- Wrong Python environment

**Fix:** Follow the advanced setup guide

### "Permission denied" 
- Script permissions issue

**Fix:** `chmod +x setup.sh`

### "Out of memory" or "killed"
- Docker doesn't have enough memory
- Increase Docker memory limit in Docker Desktop settings

---

## ✅ Success Indicators

You know everything is working when:

1. ✅ `docker-compose ps` shows all services as "Up"
2. ✅ `curl http://localhost:8001/health` returns `{"status":"healthy"}`
3. ✅ http://localhost:3001 shows the chat interface
4. ✅ You can send a message and get a response
5. ✅ No error messages in the logs

If all these work, Cappy is running perfectly! 🎉