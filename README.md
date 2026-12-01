# notes-api

A small Flask + PostgreSQL notes API used to practise containerization (Docker),
automated testing, and CI pipelines.

## Status
Phase 4 of 9: app runs in a Docker container. Compose and CI coming.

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

## Run with Docker
Build the image:

    docker build -t notes-api:local .

Run PostgreSQL and the app on a shared network (replace <password> with your .env value):

    docker network create notes-net
    docker run -d --name notes-db --network notes-net -e POSTGRES_USER=notes_user -e POSTGRES_PASSWORD=<password> -e POSTGRES_DB=notes postgres:16-alpine
    docker run -d --name notes-api --network notes-net --env-file .env -e DB_HOST=notes-db -e DB_PORT=5432 -p 127.0.0.1:8000:8000 notes-api:local

Check it: `curl http://127.0.0.1:8000/ready`

### Image design choices
- Slim base image (python:3.12-slim) for a smaller image and fewer packages to attack
- Dependencies installed before code is copied, so code changes reuse the cached layer
- Runs as a non-root user (uid 10001)
- Production server (gunicorn), not Flask's dev server
- HEALTHCHECK uses /health (liveness), not /ready, so a database outage does not mark a working app unhealthy
- No secrets in the image: settings are passed at run time; .dockerignore keeps .env out
