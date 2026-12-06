# Architecture

## 1. The system at runtime

One machine runs two containers. They talk over a private Docker network.
Only the app's port is published, and only on localhost.

```mermaid
flowchart LR
    user["You<br/>(curl or browser)"] -->|"127.0.0.1:8000"| app
    subgraph compose["Docker Compose stack (one machine)"]
        app["app container<br/>Flask + gunicorn<br/>non-root, read-only"]
        db[("db container<br/>PostgreSQL 16")]
        vol[("named volume<br/>pgdata")]
        app -->|"host name db, port 5432"| db
        db --- vol
    end
```

- The app finds the database by its **service name** (`db`). Compose gives each service a DNS name.
- Data lives in the **named volume**, not in the container. Deleting a container keeps the data.
- The app starts only after the database is **healthy** (`depends_on` with `service_healthy`).

## 2. What happens on a request

```mermaid
sequenceDiagram
    participant C as Client
    participant A as app (gunicorn)
    participant D as db (PostgreSQL)
    C->>A: GET /health
    A-->>C: 200 (no database call)
    C->>A: GET /ready
    A->>D: check the database connection (timeout 3 s)
    alt database answers
        D-->>A: ok
        A-->>C: 200 ready
    else database is down or frozen
        A-->>C: 503 generic message
        Note over A: details go to the JSON log only
    end
```

- `/health` = **liveness**: "is the process alive?" It never touches the database.
- `/ready` = **readiness**: "can it do real work?" It needs the database.
- Each request writes one JSON log line to stdout.

## 3. The CI/CD pipeline

```mermaid
flowchart LR
    dev["Developer"] -->|"push branch, open PR"| gh["GitHub Actions"]
    gh --> lint["Lint and format"]
    gh --> test["Unit tests"]
    lint --> docker["Build and smoke test<br/>(Docker Hub token only here)"]
    test --> docker
    lint --> scan["Image vulnerability scan<br/>(no secrets, informational)"]
    test --> scan
    docker -->|"push to main only:<br/>sha tag and latest"| hub[("Docker Hub")]
    bp{{"Branch protection:<br/>3 required checks, PR needed"}} -.-> docker
```

- On a pull request, the pipeline builds and tests but **never publishes**.
- On a push to `main`, it publishes the **same image it just tested**.
- The three required checks are Lint and format, Unit tests, and Build and smoke test. The scan is informational.

## 4. Security layers

| Layer | Controls | What it helps stop |
|---|---|---|
| Source | `.gitignore`, secret scanning, push protection | Passwords committed by mistake |
| Pipeline | Actions pinned to commit SHAs (enforced by a repo rule), `permissions: contents: read`, `persist-credentials: false`, registry token only in the publish job | Hijacked actions, token theft |
| Dependencies | Dependabot for Actions, pip and Docker; image scan | Known vulnerable versions |
| Image | Non-root user (uid 10001), `.dockerignore`, no secrets baked in | Privilege and secret leaks |
| Runtime | Read-only filesystem, all capabilities dropped, no-new-privileges, port bound to 127.0.0.1 | What an attacker can do after a break-in; exposure to the network |
| Errors | Generic message to clients, details in server logs | Information leaks |

## 5. How it fails (measured)

See `failure-experiments.md`. Short version:

| Failure | Behaviour |
|---|---|
| Database stopped | `/health` stays 200. `/ready` and `/notes` return 503 after approximately 8 seconds. The app recovers without a restart. |
| Database frozen | The 3-second connect timeout turns a hang into a fast 503. |
| App broken at start | A restart policy loops forever. CI smoke test catches this before publish. |
| Stop request | Gunicorn finishes work within 20 s. Docker waits up to 30 s. |

## 6. Design decisions

| Decision | Why | Trade-off |
|---|---|---|
| Docker Compose, not Kubernetes | One machine and two services. Compose is the right size. | No self-healing across machines, no rolling updates |
| One image, built once, tested, then pushed | "Test what you ship." No chance the tested image differs from the published one. | Publish happens in the same job as the smoke test |
| Unit tests mock the database; the smoke test uses a real one | Fast unit tests, plus one real integration check in CI | Mocks can hide bugs that only the smoke test catches |
| Docker Hub with a minimal-permission token | Widely used and free for public repos | On the free plan the token is account-wide. GitHub's own registry could avoid a stored token |
| Pin Actions to SHAs, update with Dependabot | A tag can be moved to malicious code. A SHA cannot. | PRs to review each week |
| Scan job separate, no secrets, informational | A hijacked scanner finds nothing to steal, and scanner outages don't block merges | A finding never blocks a merge |
| `/health` and `/ready` are separate | Don't restart an app because the database is down | Two endpoints to maintain |
| 3-second database connect timeout | Fail fast instead of hanging workers | Slow networks need a higher value |
| `restart: unless-stopped` | Recovers from one-off crashes | Cannot fix permanent bugs (a crash loop) |
| Port bound to `127.0.0.1` | Not reachable from other machines | A real server would sit behind a reverse proxy (see Project 1) |

## 7. Not covered (on purpose)

No cloud deployment, no TLS, no metrics or alerting, no database replication, no connection pooling, no autoscaling, no image signing. Later projects cover cloud, infrastructure as code, Kubernetes and monitoring.