# notes-api

[![CI](https://github.com/kabi710/notes-api/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/kabi710/notes-api/actions/workflows/ci.yml)

A small Flask + PostgreSQL notes API used to practise Docker containerization, automated testing, CI pipelines, and infrastructure reliability.

## Status

**Phase 7 of 9:** CI builds, smoke-tests, and publishes the Docker image to Docker Hub. Reliability and security improvements are next.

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

- **pytest:** 22 automated unit tests covering API behavior, input validation, configuration, and failure handling.
- **Ruff linting:** Detects potential coding mistakes and security issues.
- **Ruff formatting:** Enforces consistent Python code formatting.

Unit tests use mocked database functions and do not require PostgreSQL to be running. Real PostgreSQL integration is verified through CI smoke testing.

## Continuous Integration and Image Publishing

GitHub Actions automatically runs on every pull request and every push to `main`.

**Pipeline:** Lint + Unit Tests → Build Docker Image → Smoke Test → Publish to Docker Hub (`main` only).

| Job | What it does |
|---|---|
| **Lint and format** | Runs `ruff check .` and `ruff format --check .` |
| **Unit tests** | Runs `pytest -v` with a mocked database |
| **Build and smoke test** | Builds the Docker image, starts Flask and real PostgreSQL, waits for healthy containers, tests API endpoints, and verifies non-root execution |
| **Publish (within Docker job)** | On pushes to `main` only, tags the tested image with its commit SHA and `latest`, then uploads it to Docker Hub |

### CI Design Choices

- **Quality gates:** Docker builds run only after lint and unit tests pass using `needs: [lint, test]`.
- **Parallel execution:** Lint and unit tests run simultaneously on separate Ubuntu runners.
- **Consistent environments:** CI uses Python 3.12 and pinned development dependencies.
- **Smoke testing:** Tests `/health`, `/ready`, `POST /notes`, and `GET /notes` against real PostgreSQL.
- **Build once, test what you ship:** The same Docker image is built, tested, and published without rebuilding.
- **Commit traceability:** Every image includes the source repository and exact Git commit in its metadata labels.
- **Protected publishing:** Pull requests never publish. Docker Hub login and push steps run only on pushes to `main`.
- **Secret protection:** Docker Hub credentials are stored in GitHub Secrets, with Repo Read & Write permissions and an expiration date.
- **Least privilege:** GitHub Actions uses `permissions: contents: read` and `persist-credentials: false`.
- **Efficiency:** Jobs have timeouts, superseded PR runs are cancelled, and pip dependencies are cached.
- **Branch protection:** Changes to `main` require a pull request and all three CI checks to pass.

### CI Reliability Experiments

**Phase 6 — Lint and unit test failures**

Deliberately introduced an unused Python import and changed an HTTP response status from `201` to `200`.

Ruff and pytest detected the errors, and branch protection blocked the pull request.

**Phase 7 — Real database failure**

Deliberately changed `INSERT INTO notes` to `INSERT INTO notez`.

- Ruff passed.
- All 22 mocked unit tests passed.
- The smoke test failed because the `notez` table did not exist in PostgreSQL.
- Branch protection prevented the broken PR from being merged.

These experiments demonstrate why automated code checks, real integration testing, and branch protection are all necessary.

### Known Limitations

- **No automatic deployment:** CI publishes Docker images but does not deploy them to a cloud server.
- **Action pinning:** GitHub Actions dependencies use version tags (such as `@v5`) rather than immutable commit SHAs.
- **Repository-level secret:** The Docker Hub token is stored as a repository secret rather than a restricted GitHub Environment secret.
- **No vulnerability scanning:** Automated image vulnerability scanning is planned for Phase 8.
- **Single architecture:** Docker images are built for `linux/amd64` only.
- **No shared Docker build cache:** Fresh CI runners rebuild the Docker image each time.

## Published Docker Image

**Docker Hub:** [kabi710/notes-api](https://hub.docker.com/r/kabi710/notes-api)

Available tags:

- `latest` — Most recently published image from `main`.
- `sha-<commit>` — Image associated with a specific Git commit.

Download the latest image:

```powershell
docker pull kabi710/notes-api:latest
```

For reproducible deployments, prefer a specific SHA tag or immutable image digest.

### Published Image Verification

The published image was independently downloaded and tested in a separate Docker Compose project without the original source code.

Verified:

- The image runs as a non-root user (UID 10001).
- No `.env` file is packaged inside the application directory.
- Image metadata identifies the source GitHub repository and commit.
- Flask successfully connects to a fresh PostgreSQL database.
- `/ready`, `POST /notes`, and `GET /notes` work correctly.
- The original project's persistent PostgreSQL volume remains untouched.

## Docker Image Design

- **Slim base image:** `python:3.12-slim` reduces image size.
- **Layer caching:** Dependencies are installed before application code is copied to improve local rebuild performance.
- **Non-root execution:** Gunicorn runs as `appuser` (UID 10001).
- **Production server:** Gunicorn replaces Flask's development server.
- **Health check:** Uses `/health` rather than `/ready`, keeping liveness separate from database readiness.
- **Secret protection:** `.dockerignore` excludes sensitive files, and environment variables provide runtime configuration.

## Docker Compose Design

- **Two services:** `app` (Flask) and `db` (PostgreSQL).
- **Automatic networking:** Flask connects to PostgreSQL using the service name `db`.
- **Persistent storage:** A named volume (`pgdata`) preserves database files when containers are removed.
- **Startup ordering:** `depends_on` with `service_healthy` waits for PostgreSQL readiness before starting Flask.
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

- Real passwords and tokens are never committed to Git.
- `.env` and database backups are excluded using `.gitignore`.
- `.dockerignore` prevents unnecessary or sensitive files from entering the Docker build context.
- The Flask container runs as a non-root user.
- PostgreSQL is accessible only through the private Compose network.
- GitHub Actions uses read-only repository permissions.
- Docker Hub publishing uses a restricted access token stored in GitHub Secrets.
- Token rotation was tested successfully without interrupting image publishing.
- Branch protection requires successful CI checks before merging into `main`.

## Future Improvements

- Automated Docker image vulnerability scanning.
- Stronger GitHub Environment-based secret restrictions.
- Pin GitHub Actions dependencies to immutable commit SHAs.
- Docker build caching and multi-platform images.
- Kubernetes deployment automation and rolling updates.
- Terraform-based AWS infrastructure provisioning.
- Monitoring and alerting with Prometheus and Grafana.