# Deployment Guide - Plant Disease Classifier

Complete guide for deploying the application to different environments.

---

## Table of Contents
1. [Local Development](#local-development)
2. [Windows Deployment](#windows-deployment)
3. [Linux/Mac Deployment](#linuxmac-deployment)
4. [Docker Deployment](#docker-deployment)
5. [Production Deployment](#production-deployment)
6. [Cloud Deployment](#cloud-deployment)

---

## Local Development

### Requirements
- Python 3.8+
- 4GB RAM minimum
- 2GB free disk space

### Setup Steps

1. **Clone/Navigate to project**:
   ```bash
   cd plantmain
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv env
   ```

3. **Activate environment**:
   ```bash
   env\Scripts\activate  # Windows
   source env/bin/activate  # Mac/Linux
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Run server**:
   ```bash
   python app.py
   ```

6. **Access application**:
   - Web: http://127.0.0.1:8000
   - Docs: http://127.0.0.1:8000/docs

---

## Windows Deployment

### Option 1: Batch Script (Easiest)

```batch
run.bat
```

This automatically handles virtual environment and dependencies.

### Option 2: Manual PowerShell

```powershell
# Create virtual environment
python -m venv env

# Activate
.\env\Scripts\Activate.ps1

# Install
pip install -r requirements.txt

# Run
python app.py
```

### Requirements for Windows
- Python 3.8+ (add to PATH during installation)
- Visual C++ Build Tools (for some packages)
- Administrator access (for port binding)

---

## Linux/Mac Deployment

### Using Bash Script (Easiest)

```bash
chmod +x run.sh  # Make executable
./run.sh
```

### Manual Setup

```bash
# Create virtual environment
python3 -m venv env

# Activate
source env/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run
python app.py
```

### System Requirements
- Python 3.8+
- pip package manager
- 4GB+ RAM
- 2GB+ free disk

---

## Docker Deployment

### Prerequisites
- Docker installed and running
- Docker Compose (optional, for easier management)

### Build and Run

**Using Docker Compose** (Recommended):
```bash
docker-compose up -d
```

**Manual Docker**:
```bash
# Build image
docker build -t plant-classifier .

# Run container
docker run -p 8000:8000 plant-classifier
```

### Docker Usage

**Access application**:
- Web: http://localhost:8000
- Docs: http://localhost:8000/docs

**Stop container**:
```bash
docker-compose down  # If using compose
# OR
docker stop <container-id>
```

**View logs**:
```bash
docker logs plant-disease-classifier
```

**Interactive shell**:
```bash
docker exec -it plant-disease-classifier bash
```

### Dockerfile Features
- Multi-stage build
- Optimized for production
- Health checks included
- Proper signal handling

### Docker Compose Features
- Single command deployment
- Volume management
- Network isolation
- Optional Nginx reverse proxy

---

## Production Deployment

### Requirements
- Linux server (Ubuntu 20.04+ recommended)
- Python 3.8+
- Nginx web server
- Gunicorn WSGI server
- Supervisor or systemd for process management
- SSL certificate (for HTTPS)

### Step-by-Step Deployment

#### 1. Server Setup

**Update system**:
```bash
sudo apt-get update
sudo apt-get upgrade -y
```

**Install dependencies**:
```bash
sudo apt-get install -y \
  python3.11 \
  python3-pip \
  nginx \
  curl \
  git \
  supervisor
```

#### 2. Application Setup

**Clone application**:
```bash
cd /var/www
git clone <repo-url> plant-classifier
cd plant-classifier
```

**Create virtual environment**:
```bash
python3 -m venv venv
source venv/bin/activate
```

**Install Python dependencies**:
```bash
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn
```

#### 3. Configure Gunicorn

Create `/var/www/plant-classifier/gunicorn_config.py`:
```python
import multiprocessing

bind = "127.0.0.1:8000"
workers = min(multiprocessing.cpu_count() * 2 + 1, 8)
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000
timeout = 120
keepalive = 5
max_requests = 1000
max_requests_jitter = 100
```

**Test Gunicorn**:
```bash
gunicorn app:app --config gunicorn_config.py
```

#### 4. Configure Nginx

Create `/etc/nginx/sites-available/plant-classifier`:
```nginx
upstream app {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    client_max_body_size 10M;

    location / {
        proxy_pass http://app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }

    location /static/ {
        alias /var/www/plant-classifier/static/;
        expires 30d;
    }
}
```

**Enable site**:
```bash
sudo ln -s /etc/nginx/sites-available/plant-classifier \
          /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 5. Configure Supervisor

Create `/etc/supervisor/conf.d/plant-classifier.conf`:
```ini
[program:plant-classifier]
directory=/var/www/plant-classifier
command=/var/www/plant-classifier/venv/bin/gunicorn app:app --config gunicorn_config.py
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/plant-classifier.log
environment=PATH="/var/www/plant-classifier/venv/bin"
```

**Update and start**:
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start plant-classifier
```

#### 6. Configure HTTPS (Let's Encrypt)

**Install Certbot**:
```bash
sudo apt-get install certbot python3-certbot-nginx
```

**Get certificate**:
```bash
sudo certbot certbot --nginx -d your-domain.com
```

### Production Monitoring

**View logs**:
```bash
# Application logs
tail -f /var/log/plant-classifier.log

# Nginx logs
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

**Check status**:
```bash
sudo supervisorctl status plant-classifier
systemctl status nginx
```

**Restart services**:
```bash
sudo supervisorctl restart plant-classifier
sudo systemctl restart nginx
```

---

## Cloud Deployment

### AWS EC2 Deployment

1. **Launch EC2 instance**:
   - AMI: Ubuntu 20.04 LTS
   - Instance type: t3.medium minimum
   - Storage: 20GB EBS
   - Security group: Allow ports 80, 443

2. **SSH into instance**:
   ```bash
   ssh -i your-key.pem ubuntu@your-instance-ip
   ```

3. **Follow Linux deployment steps above**

### Heroku Deployment

**Requirements**: Procfile, requirements.txt (already provided)

```bash
# Login
heroku login

# Create app
heroku create plant-disease-classifier

# Set buildpacks
heroku buildpacks:add heroku/python

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

### Azure Deployment

1. **Create App Service**:
   - Runtime: Python 3.11
   - App Service Plan: B1 minimum

2. **Deploy via Git**:
   ```bash
   git remote add azure <azure-git-url>
   git push azure main
   ```

### Google Cloud Deployment

Using Cloud Run (serverless):
```bash
gcloud run deploy plant-classifier \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

---

## Performance Optimization

### 1. Enable Caching
```nginx
# In Nginx config
location ~* ^/static/ {
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

### 2. Gzip Compression
```nginx
gzip on;
gzip_types text/plain text/css application/json application/javascript;
gzip_min_length 256;
```

### 3. Load Balancing
```nginx
upstream app_servers {
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}
```

### 4. Database Connection Pooling
Consider adding Redis for caching predictions:
```python
# In app.py
import redis
cache = redis.Redis(host='localhost', port=6379, db=0)
```

---

## Monitoring & Maintenance

### Health Checks
```bash
# Regular health checks
while true; do
    curl http://localhost:8000/api/health
    sleep 60
done
```

### Log Rotation
```bash
# Setup compression of old logs
logrotate -d /etc/logrotate.d/plant-classifier
```

### Backup Strategy
```bash
# Backup model and config
tar -czf backup-$(date +%Y%m%d).tar.gz \
  model.h5 classes.json static/
```

### Auto-scaling (for Docker/Kubernetes)
```yaml
# kubernetes deployment
replicas: 3
resources:
  requests:
    memory: "1Gi"
    cpu: "500m"
  limits:
    memory: "2Gi"
    cpu: "1000m"
```

---

## Troubleshooting

### 502 Bad Gateway
```
Check Gunicorn is running: sudo supervisorctl status
Check app logs: tail -f /var/log/plant-classifier.log
```

### Timeout Errors
```
Increase timeout in gunicorn_config.py: timeout = 180
Update Nginx: proxy_read_timeout 180s;
```

### High Memory Usage
```
Reduce workers in gunicorn_config.py
Monitor with: ps aux | grep gunicorn
```

### Port Already in Use
```
Find process: lsof -i :8000
Kill it: kill -9 <PID>
```

---

## Security Checklist

- [ ] Use HTTPS/SSL certificate
- [ ] Enable firewall rules
- [ ] Use strong SSH keys
- [ ] Keep OS and packages updated
- [ ] Configure rate limiting
- [ ] Enable logging and monitoring
- [ ] Regular backups
- [ ] Update model periodically
- [ ] Monitor for DDoS attacks
- [ ] Secure environment variables

---

## Checklists

### Pre-Deployment
- [ ] Model file (model.h5) exists and works
- [ ] Classes file (classes.json) is correct
- [ ] Frontend (static/index.html) is complete
- [ ] All dependencies in requirements.txt
- [ ] Server has required resources
- [ ] Firewall rules are  configured
- [ ] SSL certificate ready (for HTTPS)

### Post-Deployment
- [ ] Server is accessible
- [ ] Health check endpoint works
- [ ] Prediction endpoint works
- [ ] Logs are being written
- [ ] Performance is acceptable
- [ ] Backups are automated
- [ ] Monitoring is enabled

---

**Last Updated**: 2026-02-09 | **Version**: 1.0.0
