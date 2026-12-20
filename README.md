# Paytm Merchant Intelligence

Merchant Intelligence MVP prototype. The backend provides authenticated demo sessions, tenant-scoped REST endpoints, deterministic recorded-collections/expense analytics, and an initial local Ollama Q&A adapter. The React frontend includes the responsive overview dashboard, transaction browsing/details, merchant-entered expense management, and an Ask AI page with optional browser voice input/output.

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

## Demo login and synthetic data

The MVP uses a controlled demo session, not a username/password login. There
are no merchant passwords or real Paytm credentials. The merchant UUID is the
demo selection value; the backend validates it and sets an HttpOnly session
cookie.

The seeded demo merchants are:

| Merchant | Demo merchant ID |
| --- | --- |
| Synthetic Chai Corner | `00000000-0000-4000-8000-000000000001` |
| Synthetic Book Stall | `00000000-0000-4000-8000-000000000002` |

After configuring `DATABASE_URL`, migrate and seed the development database:

```powershell
alembic -c backend\alembic.ini upgrade head
python scripts\seed_database.py
```

The seed contains fictional INR payment records from 1–19 December 2026,
including successful, failed, pending, refund, and reversal events, plus
merchant-entered-looking synthetic expenses across rent, supplies, utilities,
and other categories. All records are labelled `synthetic_fixture`.

The main endpoints are:

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/api/v1/demo/session` | Select a demo merchant and create a session |
| GET | `/api/v1/me` | Read the authenticated merchant |
| GET | `/api/v1/dashboard/summary` | Dashboard collections and recorded expenses |
| GET | `/api/v1/transactions` | List transaction records |
| GET | `/api/v1/transactions/{transaction_id}` | View one transaction |
| GET | `/api/v1/expenses` | List recorded expenses |
| POST | `/api/v1/expenses` | Add a merchant-entered expense |
| GET | `/api/v1/expenses/categories` | List expense categories |
| GET | `/api/v1/analytics/expense-breakdown` | Expense totals by category |
| GET | `/api/v1/analytics/compare` | Compare reporting periods |
| POST | `/api/v1/assistant/ask` | Ask a bounded question using the authenticated merchant’s recorded collection or expense summary |

Example login from PowerShell:

```powershell
$session = New-Object Microsoft.PowerShell.Commands.WebRequestSession
$body = '{"merchant_id":"00000000-0000-4000-8000-000000000001"}'
Invoke-WebRequest -UseBasicParsing -WebSession $session `
  -Uri http://127.0.0.1:8000/api/v1/demo/session `
  -Method Post -ContentType 'application/json' -Body $body
Invoke-WebRequest -UseBasicParsing -WebSession $session `
  -Uri http://127.0.0.1:8000/api/v1/me
```

In the browser, set `VITE_DEMO_MERCHANT_ID` in `frontend/.env`, start the
frontend, and open the app. The UI automatically calls the demo-session
endpoint, then loads Overview, Transactions, Expenses, and Insights. Ask AI
is available in navigation when the configured local Ollama service is
running. Voice input/output use browser speech APIs and depend on browser
support. The initial assistant supports collection/expense summary questions;
intent routing is keyword-based and does not yet dispatch the full analytics
tool catalogue.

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
