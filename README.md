# notes-api

A Flask + PostgreSQL notes API built as a **DevOps/Cloud/SRE portfolio project**.

The application is intentionally simple. The focus is on the engineering around it: Docker containerization, automated testing, CI/CD, image publishing, supply-chain security, runtime hardening, and measured failure experiments.

[![CI](https://github.com/kabi710/notes-api/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/kabi710/notes-api/actions/workflows/ci.yml)

**Docker image:** [kabi710/notes-api on Docker Hub](https://hub.docker.com/r/kabi710/notes-api)

## What This Project Demonstrates

| Area | Implementation | Evidence |
|---|---|---|
| Containers | Flask + Gunicorn, non-root user, Docker health checks | `Dockerfile` |
| Docker Compose | Flask + PostgreSQL, persistent volume, health-gated startup | `docker-compose.yml` |
| Testing | 26 unit tests and smoke testing against real PostgreSQL | `tests/` |
| CI/CD | Four GitHub Actions jobs, branch protection, tested-image publishing | `.github/workflows/ci.yml` |
| Supply-chain security | SHA-pinned Actions, Dependabot, secret scanning, Trivy | `.github/` |
| Runtime security | Read-only filesystem, dropped Linux capabilities, JSON logs | `docker-compose.yml` |
| Reliability | Database failure experiments, crash loops, graceful shutdown | `docs/failure-experiments.md` |

## Architecture

```mermaid
flowchart LR
    user["Developer<br/>(curl or browser)"] -->|"127.0.0.1:8000"| app
    subgraph compose["Docker Compose stack"]
        app["Flask + Gunicorn<br/>Non-root container"]
        db[("PostgreSQL 16")]
        vol[("Persistent volume<br/>pgdata")]
        app -->|"db:5432"| db
        db --- vol
    end
```

Both services run on one machine using Docker Compose. PostgreSQL is accessible only through the private Docker network.

For request flows, CI/CD diagrams, security layers, and design trade-offs, see [Architecture Documentation](docs/architecture.md).

## Quick Start

**Requirements:** Git and Docker Desktop with Docker Compose.

No local Python installation is needed to run the application in Docker.

### 1. Clone the repository

```powershell
git clone https://github.com/kabi710/notes-api.git
cd notes-api
```

### 2. Configure the environment

```powershell
Copy-Item .env.example .env
notepad .env
```

Set a strong `DB_PASSWORD` in `.env` and save the file.

The `.env` file is excluded from Git to protect credentials.

### 3. Start the application

```powershell
docker compose up -d --build --wait
```

Docker Compose builds the Flask image, starts PostgreSQL, and waits for both containers to become healthy.

### 4. Test the API

Check database readiness:

```powershell
curl.exe http://127.0.0.1:8000/ready
```

Expected:

```json
{"status":"ready"}
```

Create a note:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/notes -ContentType "application/json" -Body '{"body":"hello"}'
```

Retrieve notes:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/notes
```

### 5. Stop the application

```powershell
docker compose down
```

This removes the containers while preserving the PostgreSQL database volume.

**Warning:** `docker compose down -v` also deletes the database volume. Do not use it unless you intentionally want to delete the stored data and have verified a backup.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Liveness: checks whether Flask is running |
| GET | `/ready` | Readiness: checks PostgreSQL connectivity |
| POST | `/notes` | Creates a note using `{"body":"text"}` |
| GET | `/notes` | Retrieves the 100 newest notes |

The API returns generic error messages to clients while detailed exceptions are recorded in server logs.

## Testing and Code Quality

The project includes **26 automated unit tests** covering API behavior, input validation, configuration, error handling, and JSON logging.

Run locally using Python 3.12:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt

pytest
ruff check .
ruff format --check .
```

- **pytest:** Verifies application behavior.
- **Ruff linting:** Detects coding mistakes and enforces code-quality rules.
- **Ruff formatting:** Checks consistent Python formatting.

Unit tests mock database operations for speed and isolation. GitHub Actions additionally performs smoke testing against a real PostgreSQL container.

## CI/CD Pipeline

GitHub Actions runs automatically on pull requests and pushes to `main`.

The pipeline contains four jobs:

| Job | Responsibility |
|---|---|
| Lint and format | Runs Ruff lint and formatting checks |
| Unit tests | Executes the 26 Python tests |
| Build and smoke test | Builds the image, starts Flask and PostgreSQL, verifies API operations and non-root execution |
| Image vulnerability scan | Independently builds and scans the image using Trivy |

### Pipeline Design

- Lint and unit tests run in parallel.
- Docker build and scan jobs require lint and tests to pass.
- The Docker job builds the image once, smoke-tests it, and publishes that same image.
- Pull requests never publish Docker images.
- Pushes to `main` publish `latest` and a commit-SHA-based tag.
- The Trivy scanner runs separately without Docker Hub credentials.
- Three required CI checks and branch protection guard merges into `main`.

**Core principle: Test what you ship.**

The exact Docker image that passes the smoke test is the one published to Docker Hub.

### CI Failure Experiments

The project deliberately tested several CI failure scenarios:

- **Lint failure:** Ruff detected an unused Python import.
- **Unit test failure:** pytest detected an incorrect HTTP response status.
- **SQL bug:** Unit tests passed, but the real PostgreSQL smoke test caught an invalid SQL table name.
- **SHA enforcement:** GitHub rejected an Action referenced by a version tag instead of a full commit SHA.

These experiments demonstrated that different checks catch different categories of problems.

## Measured Results

Measurements taken on a Windows PC on **December 6, 2026**, using Docker Engine **29.9.3**.

| Metric | Measured result |
|---|---|
| Unit tests | **26 passed** |
| Docker image size | **206 MB** |
| Latest `main` CI run | **59 seconds** |
| Database stopped — `/ready` | HTTP 503 after **8.025 seconds** |
| Database frozen — `/ready` | HTTP 503 after **3.017 seconds** |
| Database recovery | `/ready` successful within **0.7 seconds** of starting the recovery measurement |
| Application restarts during database outage | **0** |
| Crash-loop experiment | **7 restarts** observed |
| Graceful shutdown | **1.02 seconds** |
| Required CI checks | **3** |
| Distinct GitHub Actions pinned to SHA | **4** |

The 0.7-second recovery measurement includes starting PostgreSQL and checking `/ready`. It is not an isolated measurement of PostgreSQL's internal startup time.

The stopped-database response took longer than expected, which remains a documented area for improvement.

Detailed experiment results: [Failure Experiments](docs/failure-experiments.md).

## Security and Reliability

### Supply-Chain Security

- Every GitHub Action is pinned to a verified full commit SHA.
- Repository settings reject unpinned GitHub Actions.
- Dependabot checks weekly for GitHub Actions, Python dependency, and Docker base-image updates.
- Dependency updates are proposed through pull requests and tested by CI.
- GitHub secret scanning and push protection are enabled.
- Git history, Docker images, and logs were audited for accidental secret exposure.
- Docker Hub credentials are stored in GitHub Secrets and are not provided to the separate vulnerability-scan job.

### Vulnerability Scanning

Trivy scans Docker images for known security vulnerabilities.

The scan on December 5, 2026, reported:

- **7 HIGH vulnerabilities**
- **0 CRITICAL vulnerabilities**

The findings involved OpenSSL and Zstandard-related packages, with fixed versions identified.

Scanning is informational: it reports vulnerabilities but does not automatically repair them or block publishing.

Outstanding findings require further investigation and remediation before production deployment.

### Runtime Hardening

The Flask container uses the following protections:

- **Non-root user:** Runs as UID 10001.
- **Read-only filesystem:** Prevents changes to the container's root filesystem.
- **Writable `/tmp`:** Uses temporary in-memory storage for Gunicorn.
- **`cap_drop: ALL`:** Removes Linux capabilities.
- **`no-new-privileges`:** Prevents processes from gaining additional privileges through execution.
- **Localhost binding:** Exposes Flask through `127.0.0.1:8000`, not the entire network.

### Logging and Shutdown

- API requests generate structured JSON logs containing HTTP method, path, status, and duration.
- Logs are written to stdout and collected by Docker.
- Gunicorn uses two workers with a 30-second worker timeout.
- Gunicorn allows up to 20 seconds for graceful shutdown.
- Docker allows 30 seconds before force-killing the container.
- `/health` and `/ready` separate application liveness from database readiness.

## Failure Experiments

Four failure scenarios were deliberately tested:

| Experiment | Result |
|---|---|
| Stop PostgreSQL | Flask remained alive; database-dependent endpoints returned HTTP 503 |
| Freeze PostgreSQL | Requests timed out after approximately 3 seconds |
| Start Flask without configuration | Docker repeatedly restarted the broken container |
| Stop Flask normally | Gunicorn shut down gracefully in approximately 1 second |

These tests demonstrated that restart policies cannot fix permanent configuration errors, database outages do not necessarily require restarting Flask, and graceful shutdown prevents abrupt termination during normal stopping.

Full documentation: [Failure Experiments](docs/failure-experiments.md).

## Evidence

### Image Vulnerability Scan

![Trivy vulnerability scan](docs/screenshots/phase8-image-scan.png)

*Informational Trivy scan showing 7 HIGH and 0 CRITICAL findings.*

### SHA Pinning Enforcement

![GitHub Actions SHA enforcement](docs/screenshots/phase8-sha-pin-enforced.png)

*GitHub rejects a workflow referencing an Action without a full commit SHA.*

### Hardened Container

![Hardened Docker container](docs/screenshots/phase8-hardened-container.png)

*Read-only filesystem, dropped Linux capabilities, no privilege escalation, and JSON logging.*

### Database Failure Experiments

![Database failure experiments](docs/screenshots/phase8-failure-experiments.png)

*Database stop and freeze experiments showing HTTP responses, timing, and recovery.*

### Fresh Clone Test

![Fresh clone test](docs/screenshots/phase9-fresh-clone.png)

*A fresh clone was built and started successfully in approximately 24.8 seconds, excluding cloning and configuration time.*

## Published Docker Image

The Docker image is publicly available:

**[Docker Hub — kabi710/notes-api](https://hub.docker.com/r/kabi710/notes-api)**

Available tags:

- `latest` — Most recently published image from `main`.
- `sha-<commit>` — Identifies the Git commit associated with the image.

Download:

```powershell
docker pull kabi710/notes-api:latest
```

The published image was independently tested in a fresh Docker Compose project without the original application source code.

Verification included non-root execution, image metadata, absence of `.env` inside the image, PostgreSQL connectivity, and working API endpoints.

For reproducible deployments, prefer a specific SHA tag or immutable image digest.

## Key Design Decisions

| Decision | Reason |
|---|---|
| Docker Compose instead of Kubernetes | Two services on one machine do not require a cluster orchestrator |
| Build once, test, then publish | Ensures the published image is the same image tested in CI |
| Mocked unit tests plus real database smoke tests | Combines fast tests with realistic integration verification |
| Separate `/health` and `/ready` | Database failures should not automatically trigger Flask restarts |
| SHA-pinned Actions with Dependabot | Reduces exposure to moved tags while supporting controlled updates |
| Separate informational Trivy job | Limits scanner access to credentials and avoids blocking CI on scanner findings |
| Persistent PostgreSQL volume | Keeps database data independent of container lifecycle |

For architecture diagrams and detailed trade-offs, see [Architecture Documentation](docs/architecture.md).

## Repository Layout

```text
notes-api/
├── .github/
│   ├── workflows/
│   │   └── ci.yml
│   └── dependabot.yml
├── notes_api/
│   ├── __init__.py
│   ├── config.py
│   ├── db.py
│   ├── logging_config.py
│   └── routes.py
├── tests/
│   ├── conftest.py
│   ├── test_config.py
│   ├── test_logging.py
│   └── test_routes.py
├── docs/
│   ├── architecture.md
│   ├── failure-experiments.md
│   ├── learning-notes/
│   └── screenshots/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── .env.example
├── .gitignore
├── .dockerignore
├── .gitattributes
├── LICENSE
└── README.md
```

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

Backups are excluded from Git because they may contain sensitive data.

A previous recovery experiment confirmed that database records survive normal container removal and can be restored from an SQL backup after intentional volume deletion.

## Known Limitations

- **No cloud deployment:** The project runs locally using Docker Compose.
- **Single PostgreSQL instance:** No replication or automatic failover.
- **No monitoring:** Metrics, dashboards, and alerting have not been implemented.
- **No connection pooling:** Database operations open new connections.
- **No application-level retries:** Temporary database failures are not automatically retried.
- **No TLS termination:** The local API is accessed over HTTP.
- **Informational vulnerability scanning:** Known vulnerabilities are reported but do not block publishing.
- **Limited dependency coverage:** Dependabot does not monitor the PostgreSQL image in `docker-compose.yml`.
- **Docker Hub token scope:** The free-plan access token is not limited to a single Docker Hub repository.
- **Single-machine orchestration:** No automatic cross-machine failover, autoscaling, or rolling deployments.

## Future Improvements

- Review and remediate outstanding Trivy findings.
- Deploy the application to AWS using Terraform.
- Introduce a managed database and secrets manager.
- Add Prometheus and Grafana monitoring and alerting.
- Implement connection pooling and application-level retries.
- Introduce Kubernetes for container orchestration and rolling deployments.
- Add image signing and stronger deployment security controls.
- Explore multi-platform image builds and improved CI build caching.

## License

This project is licensed under the [MIT License](LICENSE).