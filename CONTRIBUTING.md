# Contributing to AImage-Enhancer

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the project.

## Development Setup

### Prerequisites

- Python 3.11+
- Node.js 20+
- Docker and Docker Compose (optional, for containerized development)

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file (copy from `.env.example` if available):
   ```bash
   # Copy and modify as needed
   ```

5. Run the development server:
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Create a `.env.local` file:
   ```bash
   NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
   ```

4. Run the development server:
   ```bash
   npm run dev
   ```

## Code Style

### Python

- Follow PEP 8 style guidelines
- Use `black` for code formatting:
  ```bash
  black app/
  ```
- Use `ruff` for linting:
  ```bash
  ruff check app/
  ```
- Type hints are encouraged where appropriate

### TypeScript/React

- Follow the existing code style
- Use TypeScript for all new code
- Run the linter:
  ```bash
  npm run lint
  ```

## Testing

### Backend Tests

Run tests with pytest:
```bash
cd backend
pytest tests/ -v
```

### Frontend Tests

(Add frontend testing setup as needed)

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Ensure all tests pass
5. Run linters and formatters
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### PR Checklist

- [ ] Code follows the project's style guidelines
- [ ] Tests pass locally
- [ ] Documentation updated (if needed)
- [ ] No linter errors
- [ ] Commit messages are clear and descriptive

## Reporting Issues

When reporting issues, please include:

- Description of the issue
- Steps to reproduce
- Expected behavior
- Actual behavior
- Environment details (OS, Python/Node versions, etc.)
- Relevant logs or error messages

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Respect different viewpoints and experiences

## Questions?

Feel free to open an issue for questions or reach out to the maintainers.

