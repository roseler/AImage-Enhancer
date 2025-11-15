# Quick Start Guide

This guide will help you get the AImage-Enhancer project up and running quickly.

## Prerequisites

### For Docker (Recommended)
- Docker Desktop installed and running
- Docker Compose (usually included with Docker Desktop)
- At least 4GB RAM available for Docker

### For Local Development
- **Python 3.11+** installed
- **Node.js 20+** and npm installed
- At least 4GB RAM available
- Windows, macOS, or Linux

---

## Option 1: Run with Docker (Easiest) 🐳

This is the recommended way to run the project as it handles all dependencies automatically.

### Step 1: Navigate to Project Directory
```bash
cd AImage-Enhancer
```

### Step 2: (Optional) Create Environment File
Create a `.env` file in the project root if you want to customize settings:
```bash
# On Windows (PowerShell)
New-Item -Path .env -ItemType File

# On Linux/Mac
touch .env
```

Add any custom settings (optional):
```env
ENVIRONMENT=development
MAX_UPLOAD_SIZE=52428800
RATE_LIMIT_PER_MINUTE=10
```

### Step 3: Build and Start
```bash
docker compose up --build
```

**First time setup:**
- This will download Docker images
- Install all dependencies
- Download Real-ESRGAN model weights (this may take a few minutes)
- Build both backend and frontend

### Step 4: Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Step 5: Stop the Application
Press `Ctrl+C` in the terminal, or run:
```bash
docker compose down
```

---

## Option 2: Run Locally (Development) 💻

### Backend Setup

#### Step 1: Navigate to Backend Directory
```bash
cd backend
```

#### Step 2: Create Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

**Note:** This may take 5-10 minutes as it downloads PyTorch and Real-ESRGAN dependencies.

#### Step 4: (Optional) Create .env File
Create `backend/.env` for custom configuration:
```env
ENVIRONMENT=development
MAX_UPLOAD_SIZE=52428800
RATE_LIMIT_PER_MINUTE=10
LOG_LEVEL=INFO
```

#### Step 5: Start Backend Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

**First run:** The model weights will be downloaded automatically (may take a few minutes).

### Frontend Setup

#### Step 1: Open New Terminal
Keep the backend running and open a new terminal window.

#### Step 2: Navigate to Frontend Directory
```bash
cd frontend
```

#### Step 3: Install Dependencies
```bash
npm install
```

#### Step 4: (Optional) Create .env.local File
Create `frontend/.env.local`:
```env
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

#### Step 5: Start Frontend Server
```bash
npm run dev
```

You should see:
```
✓ Ready in X seconds
○ Local:        http://localhost:3000
```

### Step 6: Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## Testing the Application

### 1. Check Health
```bash
# Using curl
curl http://localhost:8000/health

# Or visit in browser
http://localhost:8000/health
```

### 2. Check Readiness
```bash
curl http://localhost:8000/ready
```

### 3. View API Documentation
Open http://localhost:8000/docs in your browser to see the interactive API documentation.

### 4. Test Image Enhancement
1. Open http://localhost:3000 in your browser
2. Drag and drop an image or click to upload
3. Select scale (2x or 4x)
4. Click "Enhance Image"
5. Wait for processing (CPU is slow, GPU is faster)
6. View the before/after comparison

---

## Troubleshooting

### Docker Issues

**Port already in use:**
```bash
# Check what's using the port
# Windows
netstat -ano | findstr :8000
netstat -ano | findstr :3000

# Linux/Mac
lsof -i :8000
lsof -i :3000

# Change ports in docker-compose.yml if needed
```

**Docker build fails:**
```bash
# Clean and rebuild
docker compose down
docker compose build --no-cache
docker compose up
```

**Out of memory:**
- Increase Docker Desktop memory limit (Settings → Resources)
- Close other applications

### Local Development Issues

**Python version error:**
```bash
# Check Python version
python --version  # Should be 3.11+

# Use python3 if python doesn't work
python3 --version
```

**pip install fails:**
```bash
# Upgrade pip first
python -m pip install --upgrade pip

# Try installing with --no-cache-dir
pip install --no-cache-dir -r requirements.txt
```

**Module not found errors:**
- Make sure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

**Model download fails:**
- Check internet connection
- Model weights download on first use (can be slow)
- Weights are cached in `backend/weights/` directory

**Frontend can't connect to backend:**
- Make sure backend is running on port 8000
- Check `NEXT_PUBLIC_BACKEND_URL` in `frontend/.env.local`
- Check CORS settings in backend

**Port 3000 or 8000 already in use:**
```bash
# Windows - Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac - Find and kill process
lsof -i :8000
kill -9 <PID>
```

### Performance Issues

**Slow image processing:**
- CPU inference is slow (can take 30+ seconds per image)
- For faster processing, use GPU:
  1. Install CUDA-compatible PyTorch
  2. Update `requirements.txt` with CUDA wheels
  3. Use a machine with NVIDIA GPU

**High memory usage:**
- Reduce `MAX_UPLOAD_SIZE` in config
- Process smaller images
- Enable file cleanup

---

## Common Commands

### Docker
```bash
# Start services
docker compose up

# Start in background
docker compose up -d

# View logs
docker compose logs -f

# Stop services
docker compose down

# Rebuild after code changes
docker compose up --build

# Clean everything
docker compose down -v
```

### Backend (Local)
```bash
# Start server
uvicorn app.main:app --reload

# Run tests
pytest tests/ -v

# Format code
black app/

# Lint code
ruff check app/
```

### Frontend (Local)
```bash
# Start dev server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Lint
npm run lint
```

---

## Next Steps

1. **Read the Documentation:**
   - [CONTRIBUTING.md](CONTRIBUTING.md) - Development guide
   - [DEPLOYMENT.md](DEPLOYMENT.md) - Production deployment
   - [README.md](README.md) - Project overview

2. **Explore the API:**
   - Visit http://localhost:8000/docs
   - Try the interactive API documentation

3. **Check Metrics:**
   - Visit http://localhost:8000/api/metrics/stats

4. **Customize Settings:**
   - Edit `.env` file for backend configuration
   - Adjust rate limits, file sizes, etc.

---

## Need Help?

- Check the [Troubleshooting](#troubleshooting) section above
- Review error messages in the terminal
- Check logs in `backend/logs/app.log` (if running locally)
- Open an issue on GitHub

Happy coding! 🚀

