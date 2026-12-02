# notes-api

A small Flask + PostgreSQL notes API used to practise Docker containerization, automated testing, CI/CD, and infrastructure reliability.

## Status

**Phase 5 of 9 completed:** Docker Compose stack with persistent PostgreSQL storage, health checks, automated restarts, and backup/recovery testing. CI coming next.

## API

| Endpoint | Purpose |
|---|---|
| `GET /health` | Liveness: Is the Flask application running? |
| `GET /ready` | Readiness: Can Flask reach PostgreSQL? |
| `POST /notes` | Create a note using `{"body": "text"}` |
| `GET /notes` | Retrieve the 100 newest notes |

## Run with Docker Compose

**Requirements:** Docker Desktop with Docker Compose.

1. Copy `.env.example` to `.env` and configure a strong `DB_PASSWORD`.

2. Build and start the application and database:

   ```powershell
   docker compose up -d --build
   ```

3. Check that both containers are healthy:

   ```powershell
   docker compose ps
   curl.exe http://127.0.0.1:8000/ready
   ```

4. Stop and remove the containers while preserving database data:

   ```powershell
   docker compose down
   ```

**Warning:** `docker compose down -v` also deletes the database volume. Always create and verify a backup before using it.

## Testing and Code Quality

Run from the repository root with the Python virtual environment activated:

```powershell
pytest
ruff check .
ruff format --check .
```

- **pytest:** 22 automated tests covering API behavior, input validation, configuration, and failure handling.
- **Ruff linting:** Detects potential coding mistakes and security issues.
- **Ruff formatting:** Enforces consistent Python code formatting.

Unit tests use mocked database functions and do not require PostgreSQL to be running.

Integration testing with real PostgreSQL will be added to CI in a later phase.

## Docker Image Design

- **Slim base image:** `python:3.12-slim` reduces image size.
- **Layer caching:** Dependencies are installed before application code is copied, speeding up rebuilds.
- **Non-root execution:** Gunicorn runs as `appuser` (UID 10001) with restricted permissions.
- **Production server:** Gunicorn replaces Flask's development server.
- **Health check:** Uses `/health` rather than `/ready`, so a database outage does not incorrectly mark a functioning application as unhealthy.
- **Secret protection:** `.dockerignore` excludes sensitive files, and environment variables provide runtime configuration.

## Docker Compose Design

- **Two services:** `app` (Flask) and `db` (PostgreSQL).
- **Automatic networking:** Flask connects to PostgreSQL using the service name `db`.
- **Persistent storage:** A named volume (`pgdata`) preserves database files when containers are removed.
- **Startup ordering:** `depends_on` with `service_healthy` waits for PostgreSQL to become healthy before starting Flask.
- **Network security:** Flask is accessible through `127.0.0.1:8000`. PostgreSQL's port is not published to the host.
- **Restart policy:** `restart: unless-stopped` restarts containers when their main processes unexpectedly exit, but does not restart unhealthy containers that are still running.
- **Configuration security:** Database credentials come from the Git-ignored `.env` file. Compose refuses to start if `DB_PASSWORD` is missing.

## Database Backup and Restore

### Create a backup

```powershell
docker compose exec db sh -c "pg_dump -U notes_user -d notes --clean --if-exists --no-owner -f /tmp/backup.sql"
docker compose cp db:/tmp/backup.sql ./backups/backup.sql
```

### Restore a backup

```powershell
docker compose cp ./backups/backup.sql db:/tmp/restore.sql
docker compose exec db psql -U notes_user -d notes -v ON_ERROR_STOP=1 -f /tmp/restore.sql
```

Backups are excluded from Git using `.gitignore` because they may contain sensitive data.

**Recovery experiment:** Verified that database records survive `docker compose down`. Then deliberately removed the named volume using `docker compose down -v` and successfully restored the database from a backup.

## Run Locally Without Docker Compose (Windows PowerShell)

For development and testing:

1. Create and activate a Python 3.12 virtual environment:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install development dependencies:

   ```powershell
   pip install -r requirements-dev.txt
   ```

3. Copy `.env.example` to `.env` and configure the database settings.

4. Start a local PostgreSQL instance, with port 5432 available to Windows.

5. Run Flask:

   ```powershell
   flask --app notes_api run
   ```

The recommended workflow is Docker Compose because it automatically manages both services.

## Configuration and Security

Application settings are provided through environment variables. See `.env.example` for the available settings.

- Real passwords are never committed to Git.
- `.env` and database backups are excluded using `.gitignore`.
- `.dockerignore` prevents unnecessary or sensitive files from entering the Docker build context.
- The Flask container runs as a non-root user.
- PostgreSQL is accessible only through the private Compose network.

## Future Improvements

- Automated CI checks using GitHub Actions.
- Integration and smoke testing with real PostgreSQL.
- Automated Docker image builds and publishing.
- Stronger secrets management using Docker Compose secrets or a dedicated secrets manager.
- More comprehensive dependency locking and image version pinning.
- Monitoring and deployment automation.