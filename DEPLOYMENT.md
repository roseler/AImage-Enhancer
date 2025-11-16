# Deployment Guide

This guide covers deploying AImage-Enhancer to production environments.

## Prerequisites

- Docker and Docker Compose (for containerized deployment)
- Or direct server access with Python 3.11+ and Node.js 20+
- GPU access recommended for best performance (CUDA-compatible)

## Environment Configuration

### Backend Environment Variables

Create a `.env` file in the project root with the following variables:

```bash
# Application
APP_NAME=AI Image Enhancer
ENVIRONMENT=production
API_PREFIX=/api

# CORS - IMPORTANT: Set specific origins in production!
CORS_ORIGINS=["https://yourdomain.com","https://www.yourdomain.com"]

# File Limits
MAX_UPLOAD_SIZE=52428800  # 50MB
MAX_IMAGE_DIMENSION=10000

# File Cleanup
FILE_CLEANUP_AGE_HOURS=24

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_PER_MINUTE=10

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# Stripe (if using)
STRIPE_SECRET_KEY=sk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...
```

### Frontend Environment Variables

Create `frontend/.env.local`:

```bash
NEXT_PUBLIC_BACKEND_URL=https://api.yourdomain.com
```

## Docker Deployment

### Using Docker Compose

1. Update `docker-compose.yml` for production:
   ```yaml
   services:
     backend:
       build: ./backend
       env_file: ./.env
       volumes:
         - ./backend/app/storage:/app/app/storage
         - ./weights:/app/weights  # Persist model weights
       ports:
         - "8000:8000"
       restart: unless-stopped
       # Add resource limits
       deploy:
         resources:
           limits:
             memory: 4G
     
     frontend:
       build: ./frontend
       environment:
         - NEXT_PUBLIC_BACKEND_URL=http://backend:8000
       ports:
         - "3000:3000"
       depends_on:
         - backend
       restart: unless-stopped
   ```

2. Build and start:
   ```bash
   docker compose up -d --build
   ```

### Using Docker Swarm or Kubernetes

For production, consider:
- Kubernetes with proper resource limits
- Horizontal pod autoscaling
- Persistent volumes for storage and weights
- ConfigMaps and Secrets for configuration

## Reverse Proxy Setup

### Nginx Configuration

```nginx
upstream backend {
    server localhost:8000;
}

upstream frontend {
    server localhost:3000;
}

server {
    listen 80;
    server_name yourdomain.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    # Frontend
    location / {
        proxy_pass http://frontend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
    
    # Backend API
    location /api {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Increase timeouts for image processing
        proxy_read_timeout 300s;
        proxy_connect_timeout 300s;
    }
    
    # File serving
    location /files {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
    }
    
    # Health checks
    location /health {
        proxy_pass http://backend;
        access_log off;
    }
}
```

### Caddy Configuration

```caddy
yourdomain.com {
    reverse_proxy frontend:3000
    
    reverse_proxy /api backend:8000 {
        header_up X-Real-IP {remote_host}
        header_up X-Forwarded-For {remote_host}
        header_up X-Forwarded-Proto {scheme}
    }
    
    reverse_proxy /files backend:8000
    reverse_proxy /health backend:8000
}
```

## GPU Support

For GPU acceleration, update `backend/requirements.txt`:

```txt
# Replace CPU builds with CUDA builds
torch==2.9.0+cu121
torchvision==0.24.0+cu121
--extra-index-url https://download.pytorch.org/whl/cu121
```

Update `backend/Dockerfile`:

```dockerfile
FROM nvidia/cuda:12.1.0-runtime-ubuntu22.04

# Install Python and dependencies
RUN apt-get update && apt-get install -y python3.11 python3-pip

# Rest of Dockerfile...
```

Run with GPU access:
```bash
docker run --gpus all your-image
```

## Monitoring

### Health Checks

- `/health` - Basic health check
- `/ready` - Readiness check (verifies model is loaded)
- `/api/metrics/stats` - Service statistics
- `/api/metrics/health/detailed` - Detailed health status

### Logging

Logs are written to:
- Console (stdout)
- `logs/app.log` (file)

In production, consider:
- Centralized logging (ELK, Loki, etc.)
- Log aggregation services
- Structured JSON logging (already configured)

### Metrics

Consider integrating:
- Prometheus metrics endpoint
- Application Performance Monitoring (APM)
- Error tracking (Sentry, Rollbar)

## Security Checklist

- [ ] CORS configured with specific origins (not `*`)
- [ ] HTTPS enabled with valid certificates
- [ ] Rate limiting enabled
- [ ] File size limits configured
- [ ] Environment variables secured (not in code)
- [ ] API documentation disabled in production
- [ ] Admin endpoints protected with authentication
- [ ] Regular security updates
- [ ] Firewall rules configured
- [ ] Secrets management (use secret management service)

## Performance Optimization

1. **Model Caching**: Model weights are cached after first load
2. **File Cleanup**: Configure `FILE_CLEANUP_AGE_HOURS` to prevent disk fill
3. **CDN**: Consider using CDN for serving static files
4. **Caching**: Add Redis for rate limiting and caching
5. **Load Balancing**: Use multiple backend instances behind a load balancer
6. **GPU**: Use GPU for faster inference

## Backup Strategy

1. **Model Weights**: Backup `weights/` directory
2. **Configuration**: Backup `.env` files (securely)
3. **Database**: If you add a database later, include in backups
4. **Storage**: Consider backing up important uploads/outputs

## Scaling

### Horizontal Scaling

- Run multiple backend instances
- Use load balancer (Nginx, HAProxy)
- Shared storage (S3, NFS) for uploads/outputs
- Redis for shared rate limiting state

### Vertical Scaling

- Increase CPU/RAM for single instance
- Use GPU for faster processing
- SSD storage for faster I/O

## Troubleshooting

### Model Loading Issues

- Check GPU availability: `nvidia-smi`
- Verify weights directory is accessible
- Check logs for model download errors

### High Memory Usage

- Reduce `MAX_UPLOAD_SIZE`
- Enable file cleanup
- Monitor with `/api/metrics/stats`

### Slow Processing

- Use GPU instead of CPU
- Reduce image dimensions
- Consider image preprocessing/resizing

### Rate Limiting Issues

- Adjust `RATE_LIMIT_PER_MINUTE` in config
- Check Redis connection if using distributed rate limiting

## Maintenance

### Regular Tasks

1. Monitor disk space usage
2. Review logs for errors
3. Update dependencies regularly
4. Clean up old files (automated via cleanup endpoint)
5. Monitor API usage and performance

### Updates

1. Pull latest code
2. Update dependencies: `pip install -r requirements.txt`
3. Rebuild Docker images
4. Test in staging first
5. Deploy with zero-downtime strategy

