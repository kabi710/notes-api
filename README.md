# notes-api

A small Flask + PostgreSQL notes API used to practise containerization (Docker),
automated testing, and CI pipelines.

## Status
Phase 2 of 9: application and local database working. Docker, tests, and CI are coming.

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

## Configuration
All settings come from environment variables (see .env.example). Secrets are never committed.