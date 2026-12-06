# Phase 8 — Failure Experiments

All experiments were performed locally using Docker Compose with a hardened Flask container (read-only filesystem, restricted privileges, JSON logging, and Gunicorn timeouts). A PostgreSQL backup was created before testing.

## Experiment Results

| # | Experiment | Expected | Actual Results | Conclusion |
|---|---|---|---|---|
| 1 | Stop PostgreSQL | Flask stays alive; database requests return 503 | `/health`: 200 (0.0047s); `/ready`: 503 (8.025s); `/notes`: 503 (8.059s). Recovery: 0.7s; app restarts: 0. | Flask remained available and recovered without restarting. However, database failures were slower than expected. |
| 2 | Freeze PostgreSQL (`docker compose pause db`) | Flask remains alive; database requests time out | `/health`: 200 (0.0046s); `/ready`: 503 (3.017s); `/notes`: 503 (3.008s). After unpausing, `/ready` returned 200. | Database timeout handling worked during the freeze. |
| 3 | Start Flask without configuration using a restart policy | Container repeatedly crashes and restarts | `status=restarting`, `restarts=7`, `lastExitCode=3`. | Restart policies cannot fix permanent configuration errors, such as a missing `DB_PASSWORD`. |
| 4 | Stop Flask normally | Gunicorn shuts down gracefully | Stopped in **1.02s**. Logs showed `Handling signal: term`, both workers exiting, and `Shutting down: Master`. | Graceful shutdown worked within Docker's 30-second grace period. |

## Key Findings

- **Liveness vs readiness:** `/health` remained available when PostgreSQL failed, while `/ready` returned HTTP 503.
- **Stopped vs frozen database:** Stopped database requests took approximately 8 seconds, while frozen database requests took approximately 3 seconds.
- **Recovery:** Flask reconnected successfully after PostgreSQL restarted without restarting the application container.
- **Data persistence:** PostgreSQL retained 7 notes after the database restart.
- **Crash loops:** Docker repeatedly restarted a container with missing configuration, demonstrating that restart policies cannot repair permanent errors.
- **Graceful shutdown:** Gunicorn shut down normally in approximately 1 second.
- **Logging:** Structured JSON logs recorded HTTP errors and technical exceptions, while API clients received generic error responses.
- **Security audit:** No database password was found in the inspected Git history, Docker image metadata/history, or application logs.

## Known Issues and Limitations

- **Vulnerability scanning (December 5, 2026):** Trivy reported **7 HIGH vulnerabilities and 0 CRITICAL**, involving OpenSSL and Zstandard-related packages. Fixes were listed. The scan is informational, so publishing was not blocked. These findings require review and remediation before production deployment.
- **Slow database failure detection:** When PostgreSQL was stopped, `/ready` and `/notes` took approximately 8 seconds to return HTTP 503. Further DNS and connection-timeout investigation is needed.
- **No automated monitoring or alerting:** Outages currently require manual investigation. Monitoring with Prometheus and Grafana is planned for a later project.
- **Single PostgreSQL instance:** No database replication or automatic failover. Data recovery depends on backups.
- **Single-machine deployment:** Docker Compose is not a production orchestration platform.
- **Dependency coverage:** Dependabot does not currently monitor `postgres:16-alpine` in `docker-compose.yml`.
- **Credential scope:** The Docker Hub token is stored as a GitHub repository secret and has account-wide repository access under the current Docker Hub setup.

## Conclusion

These experiments demonstrated how the Flask application responds to database outages, unresponsive dependencies, repeated container crashes, and shutdown signals.

The application maintained liveness during database failures, recovered connectivity without restarting, and preserved its database records.

The experiments also identified areas for improvement, particularly database failure response times, vulnerability remediation, and automated monitoring.