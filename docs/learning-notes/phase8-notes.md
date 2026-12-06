# Phase 8 Notes: Reliability and Security

## 1. Why pin GitHub Actions to a SHA instead of a tag?

Version tags like `@v5` can be moved to different code. A full commit SHA identifies one exact version.

In 2026, attackers compromised Trivy Action's version tags, temporarily redirecting them to malicious code that could steal CI secrets.

SHA pinning helps prevent unexpected code changes.

## 2. What does "Require full-length commit SHA" do?

GitHub rejects workflows using actions without full commit SHAs.

I deliberately changed a pinned action to `actions/checkout@v7`. GitHub rejected the workflow, proving the security rule worked.

## 3. Why does the scan job have no secrets?

The Trivy scanner doesn't need credentials to scan my Docker image.

- **Docker job:** Uses `DOCKERHUB_TOKEN` to publish images.
- **Scan job:** Runs on a separate runner without the Docker Hub token.

This reduces the risk of credential theft if the scanner is compromised.

## 4. What does vulnerability scanning do?

Trivy checks Docker images for known security vulnerabilities (CVEs).

My scan found **7 HIGH and 0 CRITICAL vulnerabilities**, involving OpenSSL and Zstandard-related packages.

A scan doesn't automatically fix vulnerabilities or guarantee an image is secure.

To investigate findings, I check their severity, whether the affected software is used, and whether a fixed version is available. Updates should be tested through PRs.

## 5. What does Dependabot do?

Dependabot checks for newer versions of GitHub Actions, Python libraries, and Docker base images.

It automatically proposes updates through pull requests.

My CI pipeline tests those updates before I decide whether to merge them.

## 6. Why JSON logs and stdout?

JSON logs organize information into named fields such as HTTP method, path, status code, and response time.

This makes troubleshooting and filtering easier.

Logs go to **stdout** (standard output), where Docker collects them. I can view them using `docker compose logs app`.

## 7. What do the container security settings do?

- **`read_only: true`:** Prevents modifications to the container's root filesystem.
- **`cap_drop: ALL`:** Removes unnecessary Linux capabilities.
- **`no-new-privileges`:** Prevents processes from gaining additional privileges through execution.

These restrictions reduce what an attacker could do inside the container.

## 8. Why must Docker's shutdown timeout be longer?

Gunicorn gets up to **20 seconds** to finish ongoing requests during shutdown.

Docker allows **30 seconds** before force-killing the container.

This gives Gunicorn enough time to shut down gracefully.

My container stopped normally in **1.02 seconds**.

## 9. Stopped vs frozen PostgreSQL

- **Stopped:** PostgreSQL shuts down completely. My `/ready` request returned HTTP 503 after approximately **8 seconds**.
- **Frozen:** PostgreSQL remains running but cannot respond. My `/ready` request returned HTTP 503 after approximately **3 seconds**.

`connect_timeout=3` limits how long Flask waits when establishing a database connection. It doesn't necessarily limit an SQL query that's already running.

After restarting PostgreSQL, Flask recovered without restarting its container.

## 10. What does a restart policy fix?

`restart: unless-stopped` tells Docker to automatically restart containers after unexpected crashes.

It can help recover from temporary failures but cannot fix permanent configuration problems.

I deliberately started Flask without `DB_PASSWORD`.

Docker restarted the container **7 times**, but it kept crashing with exit code `3`.


## Key Takeaway

Phase 8 taught me to improve CI supply-chain security, scan Docker images, restrict container privileges, and investigate application failures.

I also learned to measure database recovery, understand crash loops, and verify graceful shutdown.

**Main lesson:** A reliable system must not only work when everything is healthy, but also behave predictably when things fail.