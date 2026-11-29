# Phase 1 — Docker Fundamentals

## 1. Image, Container & Registry
- **Image:** Packaged application with its dependencies.
- **Container:** An instance created from an image.
- **Registry:** Online storage for images (e.g., Docker Hub).

Analogy: Image = Game files, Container = Running game, Registry = Game download store.

## 2. Container vs VM
- **VM:** Has its own OS kernel; generally heavier.
- **Container:** Shares the host's kernel; generally lighter and faster.
- Docker Desktop uses WSL2 to run Linux containers on Windows.

## 3. What Happens During `docker run`?
1. Docker CLI contacts Docker Engine.
2. Engine checks for the image locally.
3. If missing, downloads it from Docker Hub.
4. Creates and starts a container.

## 4. Port Publishing
`127.0.0.1:8080:80` means:
- `127.0.0.1` — Local computer only.
- `8080` — Laptop port.
- `80` — Container port.

Docker forwards requests from laptop port 8080 to container port 80.

## 5. Container Files
- `docker stop` — Stops container; files remain.
- `docker start` — Restarts the same container.
- `docker rm` — Deletes container and its writable filesystem.

Files stored only inside a removed container are lost.

## 6. PostgreSQL & Volumes
PostgreSQL stores information in database tables.

Removing the PostgreSQL container **and its anonymous volume** deleted our notes table.

**Solution:** Named Docker volumes preserve database files independently of containers.

## 7. Root User & Security
- `root` = Linux administrator.
- Running applications as root increases security risks.
- Prefer non-root users with limited permissions.

## 8. Docker Command Cheat Sheet

| Command | Purpose |
|---|---|
| `docker run` | Create and start container |
| `docker images` | List images |
| `docker ps` | Show running containers |
| `docker ps -a` | Show all containers |
| `docker logs` | View container logs |
| `docker exec` | Execute commands inside container |
| `docker stop` | Stop container |
| `docker start` | Restart stopped container |
| `docker rm` | Remove container |

## Key Takeaway
Docker helps package, run, and manage applications consistently. I learned container lifecycle management, networking, persistent storage, and basic security concepts.