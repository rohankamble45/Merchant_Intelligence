# Paytm Merchant Intelligence

Repository foundation for the Merchant Intelligence MVP. The backend currently exposes only a health check; the frontend is an application shell. No financial calculations, database schema, authentication, or Ollama integration are implemented yet.

## Prerequisites

- Python 3.11 or newer
- Node.js and npm (use the versions recorded by the project lockfile/toolchain)

## Backend

From the repository root:

```powershell
py -m venv backend\.venv
backend\.venv\Scripts\Activate.ps1
python -m pip install -e "backend[dev]"
uvicorn app.main:app --app-dir backend --reload
```

Health endpoint: GET http://127.0.0.1:8000/api/v1/health

Run tests and checks:

```powershell
python -m pytest backend\tests
python -m ruff check backend
python -m ruff format --check backend
```

## Frontend

From the repository root:

```powershell
cd frontend
npm ci
npm run dev
```

Run tests, type-check/build and lint:

```powershell
npm test
npm run build
npm run lint
npm run format:check
```

Copy the root .env.example to .env for local configuration when needed. It contains placeholders only. Do not place credentials or production data in the repository.
