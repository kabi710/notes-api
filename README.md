# notes-api

![CI](https://github.com/kabi710/notes-api/actions/workflows/ci.yml/badge.svg?branch=main)

A small Flask + PostgreSQL notes API used to practise Docker containerization, automated testing, CI pipelines, and infrastructure reliability.

## Status

**Phase 6 of 9:** GitHub Actions CI automatically runs linting, formatting checks, and unit tests on pull requests and pushes to `main`. Docker image builds, smoke testing, and publishing are coming next.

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

## Continuous Integration

GitHub Actions automatically runs on every pull request and every push to `main`.

| Job | Commands |
|---|---|
| **Lint and format** | `ruff check .`, `ruff format --check .` |
| **Unit tests** | `pytest -v` |

### CI Design Choices

- **Consistent checks:** CI runs the same commands as the local pre-push routine, making failures easier to reproduce and troubleshoot.
- **Parallel execution:** Both jobs run simultaneously on separate, fresh Ubuntu runners using Python 3.12.
- **Pinned dependencies:** Development tool versions are specified in `requirements-dev.txt` for consistent testing.
- **Least privilege:** `permissions: contents: read` restricts the workflow's GitHub token to read-only repository access.
- **Timeouts:** Jobs are limited to 10 minutes to prevent indefinite execution.
- **Concurrency control:** Older runs for the same branch are cancelled when newer runs start.
- **Dependency caching:** pip downloads are cached between runs to reduce installation time.
- **Branch protection:** Changes to `main` require a pull request and successful lint and unit test checks before merging.

### CI Reliability Experiment

To verify that the pipeline detects failures, I deliberately introduced two mistakes:

1. Added an unused Python import, causing Ruff linting to fail.
2. Changed an API response status from `201` to `200`, causing pytest tests to fail.

GitHub Actions correctly reported both failures.

Branch protection prevented the broken pull request from being merged into `main`. A direct push to `main` was also rejected.

I then used `git revert` to restore the working code and confirmed that both CI jobs passed again.

**Scope:** This phase implements Continuous Integration (automated code checks), not Continuous Deployment. Docker image builds, integration smoke tests, and image publishing are planned for Phase 7.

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

### Create a Backup

```powershell
docker compose exec db sh -c "pg_dump -U notes_user -d notes --clean --if-exists --no-owner -f /tmp/backup.sql"
docker compose cp db:/tmp/backup.sql ./backups/backup.sql
```

### Restore a Backup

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
- GitHub Actions uses read-only permissions and does not require database secrets for unit testing.
- Branch protection requires successful CI checks before merging into `main`.

## Future Improvements

- Automated Docker image builds and publishing through GitHub Actions.
- Integration and smoke testing with real PostgreSQL.
- Stronger secrets management using Docker Compose secrets or a dedicated secrets manager.
- More comprehensive dependency locking and image version pinning.
- Monitoring and deployment automation.