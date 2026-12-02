# Phase 5 — Docker Compose

## 1. Key Concepts

**1. Why Docker Compose?**

Docker Compose manages multiple containers using one configuration file (`docker-compose.yml`). Instead of manually creating networks and starting containers, we use `docker compose up -d`.

**2. Services and Networking**

A service defines how a container runs. Our two services are `app` (Flask) and `db` (PostgreSQL). Compose creates a shared network, allowing Flask to find PostgreSQL using the service name `db`.

**3. Docker Volumes**

- **Anonymous volume:** Docker-managed storage with an automatically generated name.
- **Named volume:** Docker-managed storage with a recognizable name.
- **Bind mount:** Connects a folder on the host computer to a container.

We use the named volume `pgdata` to preserve PostgreSQL data when containers are removed.

**4. `docker compose down` vs `down -v`**

- `docker compose down` removes containers and the Compose network but keeps the database volume.
- `docker compose down -v` also deletes the database volume, causing data loss unless a backup exists.

**5. Health Checks and Startup Order**

`depends_on` with `service_healthy` ensures PostgreSQL is ready to accept connections before Flask starts.

**6. Database Security**

PostgreSQL's port 5432 is not published to the host. Only Flask is accessible through `127.0.0.1:8000`, reducing unnecessary database exposure.

**7. Database Passwords**

PostgreSQL uses `DB_PASSWORD` when initializing a new database. Changing `.env` later does not automatically change the password stored in an existing database.

**8. Restart Policy**

`restart: unless-stopped` automatically restarts containers when their main processes exit unexpectedly, unless deliberately stopped.

It does not restart containers merely because they are marked `unhealthy`.

**9. Disaster Recovery Experiment**

We verified that PostgreSQL data survives `docker compose down` because it is stored in a named volume.

We then deliberately deleted the volume using `docker compose down -v`, confirmed the notes table was gone, and restored the database using a `pg_dump` backup.

## 2. Key Takeaway

I learned how to manage multiple containers with Docker Compose, configure private networking, preserve database data using named volumes, control startup order, implement restart policies, and perform database backup and recovery.