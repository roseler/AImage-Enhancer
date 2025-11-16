# AImage-Enhancer (FastAPI + Next.js + Real-ESRGAN)

Upscale images by 2× or 4× with AI using Real-ESRGAN. Full-stack, Dockerized, and ready for local dev or cloud deploy. Optional Stripe scaffolding included for future subscriptions.

## Features
- Real-ESRGAN super-resolution (automatic weight download)
- FastAPI backend with file uploads and CORS
- Next.js 14 frontend with drag-and-drop upload and before/after preview
- Docker Compose for one-command startup
- Static serving of input/output images from the backend
- **File size validation and limits** - Prevents DoS attacks
- **Rate limiting** - Protects against abuse
- **Structured logging** - JSON and text formats
- **Health check endpoints** - `/health` and `/ready` for monitoring
- **File cleanup** - Automatic cleanup of old uploads
- **Comprehensive error handling** - User-friendly error messages
- **File content validation** - Magic byte and MIME type checking
- **Metrics endpoint** - Service statistics and monitoring
- **CI/CD pipeline** - GitHub Actions for automated testing
- **Code quality tools** - Black, Ruff, MyPy configurations
- Future: Stripe subscription endpoints scaffolding

## Quick Start

### Option 1: Docker (Recommended) 🐳

The easiest way to run the project:

```bash
# 1) Navigate to project directory
cd AImage-Enhancer

# 2) Build and start (first time downloads models - may take a few minutes)
docker compose up --build

# Access:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

**Stop:** Press `Ctrl+C` or run `docker compose down`

### Option 2: Local Development 💻

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate

# Install dependencies (takes 5-10 minutes)
pip install -r requirements.txt

# Start server
uvicorn app.main:app --reload
```

#### Frontend Setup (in a new terminal)
```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

**Access:** http://localhost:3000

> 📖 **For detailed step-by-step instructions, see [QUICK_START.md](QUICK_START.md)**

## Production Notes
- Use a GPU host for best performance (install CUDA torch wheels in `requirements.txt` or Dockerfile).
- Put the backend behind a reverse proxy (Nginx/Caddy) with HTTPS.
- **Configure CORS** - Set `CORS_ORIGINS` in `.env` with specific domains (not `*`).
- **Set environment variables** - Copy `.env.example` and configure for production.
- Move storage to a persistent volume (S3/minio) if needed; update URLs accordingly.
- See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment guide.

## New Features & Improvements

### Security
- ✅ File size validation (configurable `MAX_UPLOAD_SIZE`)
- ✅ Rate limiting (configurable per minute)
- ✅ File content validation (magic bytes + MIME types)
- ✅ Environment-based CORS configuration
- ✅ Image dimension limits

### Monitoring & Operations
- ✅ Health check endpoints (`/health`, `/ready`)
- ✅ Metrics endpoint (`/api/metrics/stats`)
- ✅ Structured logging (JSON/text formats)
- ✅ File cleanup utility (`/api/admin/cleanup`)

### Code Quality
- ✅ Unit tests (pytest)
- ✅ Integration tests
- ✅ Type checking (mypy)
- ✅ Code formatting (black)
- ✅ Linting (ruff)
- ✅ CI/CD pipeline (GitHub Actions)

### Developer Experience
- ✅ Comprehensive error handling
- ✅ Custom exception classes
- ✅ Async file I/O support
- ✅ Development documentation (CONTRIBUTING.md)
- ✅ Deployment guide (DEPLOYMENT.md)

## Stripe Subscriptions (Future)
1. Create products/prices in Stripe dashboard.
2. Add `/api/billing/create-checkout-session` and `/api/billing/portal` endpoints in the backend using your `STRIPE_SECRET_KEY`.
3. Add a webhook endpoint (e.g., `/api/billing/webhook`) and verify with `STRIPE_WEBHOOK_SECRET`.
4. Gate the `/api/enhance` route by auth/entitlements (JWT or Clerk/Auth0).

## Troubleshooting
- First run downloads ESRGAN weights — allow time and ensure the container has network access.
- CPU inference is slow; prefer GPU.
- If Pillow errors on formats, the backend converts to RGB/RGBA automatically.

## License
MIT