# notes-api

A small Flask + PostgreSQL notes API used to practise containerization (Docker),
automated testing, and CI pipelines.

## Status
Phase 3 of 9: unit tests and linting in place. Docker and CI coming.

## API
| Endpoint | Purpose |
|---|---|
| GET /health | Liveness: is the app running? |
| GET /ready | Readiness: can the app reach PostgreSQL? |
| POST /notes | Create a note: {"body": "text"} |
| GET /notes | List the 100 newest notes |

## Run locally (Windows PowerShell)
1. Python 3.12: py -3.12 -m venv .venv ; .\.venv\Scripts\Activate.ps1
2. pip install -r requirements-dev.txt
3. Copy .env.example to .env and set a strong DB_PASSWORD
4. Start PostgreSQL: docker run -d --name notes-db -e POSTGRES_USER=notes_user
   -e POSTGRES_PASSWORD=<same password> -e POSTGRES_DB=notes -p 127.0.0.1:5432:5432 postgres:16-alpine
5. flask --app notes_api run

## Testing and code quality
Run these from the repo root with the venv active (no database needed):

    pytest                    # 22 unit tests; database layer is mocked
    ruff check .              # lint, including security rules
    ruff format --check .     # formatting check

Tests run in isolation: a fixture blocks any real database connection. Unit tests
verify application logic and failure handling; SQL against real PostgreSQL is
covered later by a smoke test in CI.

## Configuration
All settings come from environment variables (see .env.example). Secrets are never committed.