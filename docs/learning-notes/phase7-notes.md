# Phase 7 — CI: Build, Smoke Test, and Publish

## 1. Key Concepts

**1. What does `needs:` do?**

`needs: [lint, test]` ensures the Docker job starts only after lint and unit tests pass. If either fails, the Docker job is skipped, saving time and resources.

**2. What is a smoke test?**

A smoke test checks whether the real application works with its dependencies.

My 22 unit tests use a mocked database, while the smoke test uses real Flask and PostgreSQL.

I deliberately changed `INSERT INTO notes` to `INSERT INTO notez`. Ruff and unit tests passed, but the smoke test failed because the `notez` table didn't exist.

**3. Why build the image once?**

I build, smoke-test, and publish the same Docker image. Rebuilding after testing could produce a different image.

This follows **"test what you ship."**

**4. SHA tag vs `latest`**

- **SHA tag:** Identifies the image built from a specific Git commit, useful for tracing and rollbacks.
- **`latest`:** Points to the newest published image from `main` and changes over time.

For reliable deployments, use a specific SHA tag or image digest.

**5. Secret vs variable**

- **Secret:** Sensitive information, such as `DOCKERHUB_TOKEN`.
- **Variable:** Non-sensitive information, such as `DOCKERHUB_USERNAME`.

GitHub securely stores the token, while the username can be publicly visible.

**6. Why can't PRs publish images?**

Two protections:

1. The publishing steps run only on pushes to `main`, using an `if:` condition.
2. Ordinary forked PRs cannot access repository secrets.

I confirmed that PRs run smoke tests but skip publishing.

**7. Why restrict forked PRs?**

Strangers can fork my public repository and submit PRs containing potentially malicious code.

GitHub restricts secrets for ordinary forked PRs. `pull_request_target` is riskier because it can run with privileged access to the target repository.

My workflow uses `pull_request`.

**8. What does `docker compose up --wait` do?**

It waits until containers are running and healthy before continuing.

Without it, I would need to check container status manually or repeatedly. This is more reliable than fixed `sleep` commands.

**9. Docker Hub token permissions and rotation**

My token has **Repo Read & Write** permissions and an expiration date.

To rotate it:

1. Generate a new token.
2. Update `DOCKERHUB_TOKEN` in GitHub Secrets.
3. Delete the old token.
4. Verify Docker Hub login and publishing.

I successfully tested token rotation in Phase 7.

**10. What are the pipeline's limitations?**

- **Not CD:** Images are published but not automatically deployed.
- **Secrets:** Docker Hub token is a repository-level secret.
- **Security:** No automated vulnerability scanning yet.
- **Architecture:** Linux AMD64 only.
- **Caching:** No shared Docker build cache between CI runs.

## 2. Practical Experiments

During Phase 7, I:

1. Configured Docker Hub and stored credentials securely in GitHub.
2. Automated Docker builds and smoke tests after lint and unit tests.
3. Verified PRs cannot publish images.
4. Published the tested image from `main` using SHA and `latest` tags.
5. Pulled and ran the image without the original source code.
6. Verified non-root execution, absence of `.env`, and Git commit labels.
7. Deliberately broke SQL: unit tests passed, but the smoke test failed.
8. Confirmed branch protection blocked the broken PR.
9. Rotated the Docker Hub token and verified publishing still worked.

## 3. Key Takeaway

Phase 7 taught me to automatically build, test, and publish Docker images through GitHub Actions.

I learned to test real application/database interactions, secure publishing credentials, identify image versions, and troubleshoot CI failures.

**Most important lesson:** Build once, test the actual application, and publish only after all required checks pass.