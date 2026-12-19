# Paytm Merchant Intelligence

Merchant Intelligence MVP prototype. The backend provides authenticated demo sessions, tenant-scoped REST endpoints and deterministic recorded-collections/expense analytics. The React frontend implements the responsive overview dashboard, transaction browsing/details, and merchant-entered expense management. The assistant remains deferred.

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

## Database

The database uses PostgreSQL. Configure DATABASE_URL with a local development database before running migrations or the seed command. Database integration tests require TEST_DATABASE_URL to point to a dedicated local database whose name contains test. Never point these commands at production or a shared environment.

From the repository root, in PowerShell:

```powershell
$env:DATABASE_URL = "postgresql+psycopg://USER:PASSWORD@localhost:5432/merchant_intelligence_dev"
alembic -c backend\alembic.ini upgrade head
python scripts\seed_database.py
```

To migrate and run database tests, configure a separate, empty test database:

```powershell
$env:TEST_DATABASE_URL = "postgresql+psycopg://USER:PASSWORD@localhost:5432/merchant_intelligence_test"
./scripts/migrate_test_db.ps1
python -m pytest backend\tests
```

## Database

The database uses PostgreSQL. Configure DATABASE_URL with a local development database before running migrations or the seed command. Database integration tests require TEST_DATABASE_URL to point to a dedicated local database whose name contains test. Never point these commands at production or a shared environment.

From the repository root, in PowerShell:

```powershell
$env:DATABASE_URL = "postgresql+psycopg://USER:PASSWORD@localhost:5432/merchant_intelligence_dev"
alembic -c backend\alembic.ini upgrade head
python scripts\seed_database.py
```

To migrate and run database tests, configure a separate, empty test database:

```powershell
$env:TEST_DATABASE_URL = "postgresql+psycopg://USER:PASSWORD@localhost:5432/merchant_intelligence_test"
./scripts/migrate_test_db.ps1
python -m pytest backend\tests
```

## Frontend

From the repository root:

```powershell
cd frontend
npm ci
npm run dev
```

For the dashboard demo session, copy `frontend/.env.example` to
`frontend/.env`. Its merchant UUID is only a demo-selection value; the
backend validates it and establishes the server-side session. Configure
`MI_SESSION_SIGNING_SECRET` (at least 32 bytes), database settings, and
allowed origins for the backend separately. No browser environment
variable contains a secret.

Run tests, type-check/build and lint:

```powershell
npm test
npm run build
npm run lint
npm run format:check
```

Copy the root .env.example to .env for local configuration when needed. It contains placeholders only. Do not place credentials or production data in the repository.
