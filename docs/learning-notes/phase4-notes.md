# Phase 4 — Dockerizing the App

## 1. Before and After

| Feature                          | Naive Image   | Optimized Image       |
| -------------------------------- | ------------- | --------------------- |
| Base image                       | `python:3.12` | `python:3.12-slim`    |
| Image size                       | 428MB         | 50.3MB                |
| Runs as                          | root          | appuser (UID 10001)   |
| Code change reinstalls packages? | Yes           | No (cached)           |
| Health check                     | No            | Yes, every 15 seconds |

## 2. Key Concepts

**1. Image vs Container**

An image is a packaged application with its dependencies. A container is an instance created from that image.

**2. Docker Layers and Caching**

Docker builds images in layers. Unchanged layers can be reused during rebuilding. Installing dependencies before copying application code prevents unnecessary package reinstalls.

**3. Build Context and `.dockerignore`**

The build context contains files Docker can access during a build. `.dockerignore` excludes unnecessary or sensitive files, such as `.env`, `.venv`, and `.git`.

**4. Why Run as Non-Root?**

Running as a non-root user limits application permissions and reduces security risks if the application is compromised.

**5. Why Use `/health` Instead of `/ready`?**

`/health` checks whether Flask is alive. `/ready` checks whether Flask can reach PostgreSQL. A database outage should not make a healthy application container appear unhealthy.

**6. Why Can't Flask Use `127.0.0.1` to Reach PostgreSQL?**

Inside the Flask container, `127.0.0.1` refers to that container itself, not PostgreSQL. Both containers communicate through the `notes-net` Docker network using `notes-db:5432`.

## 3. Key Takeaway

I learned how to build smaller, more secure Docker images, optimize build caching, run applications as non-root users, configure health checks, connect containers through Docker networking, and verify graceful shutdowns.
