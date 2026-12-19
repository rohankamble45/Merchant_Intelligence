# Build Log

**Purpose:** Evidence of repository changes and checks actually executed. No financial features, database tables, or Ollama integration have been implemented.

## 2026-12-19 — Milestone 0: Repository foundation

- **Scope:** Created Python/FastAPI backend project and health endpoint; Vite React/TypeScript frontend shell; test/lint/format configs; requested directory structure; environment example, ignore rules, README setup steps.
- **Changed files:** .gitignore, .env.example, README.md; backend/pyproject.toml, backend/app/__init__.py, backend/app/main.py, backend/tests/test_health.py; frontend/package.json, frontend/package-lock.json, frontend/index.html, frontend/vite.config.ts, frontend/vitest.config.ts, frontend/tsconfig.json, frontend/tsconfig.app.json, frontend/tsconfig.node.json, frontend/eslint.config.js, frontend/.prettierrc.json, frontend/.prettierignore, frontend/src/main.tsx, frontend/src/app/App.tsx, frontend/src/app/styles.css, frontend/tests/setup.ts, frontend/tests/app.test.tsx; .gitkeep files in requested empty module/data directories.
- **Environment:** Python 3.13.5; Node.js 25.9.0; npm 11.12.1. Installed backend dependencies into backend/.venv and frontend dependencies with a workspace-local npm cache. Frontend lockfile generated.
- **Commands executed and final results:**
  - python -m venv backend\.venv — passed.
  - backend\.venv\Scripts\python -m pip install -e "backend[dev]" — passed.
  - npm.cmd --cache .npm-cache install — passed; audited frontend dependencies, zero vulnerabilities after upgrading to Vite 8.4.4, Vitest 4.1.12, and compatible React plugin.
  - backend\.venv\Scripts\python -m pytest backend\tests — passed, 1 test.
  - backend\.venv\Scripts\ruff check --no-cache backend — passed.
  - backend\.venv\Scripts\ruff format --check --no-cache backend — passed, 3 files formatted.
  - npm.cmd test — passed, 1 test.
  - npm.cmd run build — passed; TypeScript check and Vite production build completed.
  - npm.cmd run lint — passed.
  - npm.cmd run format:check — passed.
  - npm.cmd audit — passed; zero vulnerabilities.
  - git diff --check — passed.
- **Failures and corrections:** Initial install/check attempts hit sandbox write restrictions; reran with approval and project-local environments/cache. First frontend build exposed duplicate Vite type versions; aligned Vite/Vitest and separated their configs. First audit found six advisories (three moderate, three critical) in old Vite/Vitest dependency versions; upgraded compatible releases and confirmed zero advisories. One initial Ruff import-order check failed and was corrected. Prettier initially scanned generated build output; added an ignore file and reran successfully.
- **Limitations:** Health endpoint is a minimal process-level check only; it does not probe external services. No original project specifications were edited. Full API contract reconciliation remains separate work.
- **Review/approval:** User approved the proposed Milestone 0 file/dependency plan before implementation.
- **Follow-up:** Review dependency updates when vulnerabilities/advisories change; complete approved-spec synchronization before feature milestones.
