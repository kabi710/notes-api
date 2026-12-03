# Phase 6 — CI with GitHub Actions

## 1. Key Concepts

**1. Why do we need CI?**

CI (Continuous Integration) automatically checks code whenever a pull request is opened or updated, or changes are pushed to `main`. Unlike manual checks on my laptop, CI runs automatically, so I cannot accidentally forget to test my code.

**2. Workflow, Event, Job, Runner, Step, and Action**

- **Workflow:** The entire automated checking process defined in `.github/workflows/ci.yml`.
- **Event:** What triggers the workflow, such as a pull request or push to `main`.
- **Job:** A group of tasks, such as linting or unit testing.
- **Runner:** A temporary computer provided by GitHub to execute a job.
- **Step:** One task within a job, such as running `pytest`.
- **Action:** A reusable tool, such as `actions/checkout`, that downloads the repository onto the runner.

**3. Why use a fresh machine?**

Each CI job runs on a fresh Linux runner. This helps detect missing dependencies, missing files, and environment-specific problems that might be hidden on my Windows laptop.

**4. How does CI determine pass or fail?**

CI uses command exit codes:

- **Exit code 0:** Success.
- **Non-zero exit code:** Failure.

If a step fails, the job is marked failed and subsequent normal steps are skipped.

**5. Why run lint and test jobs in parallel?**

Linting and unit testing are independent checks. Running them simultaneously on separate runners reduces the total time needed to verify changes.

**6. Why `permissions: contents: read`?**

It gives the GitHub Actions workflow read-only access to the repository through its temporary token.

This follows the principle of least privilege: give automation only the permissions it needs.

**7. What does the pip cache do?**

The pip cache stores downloaded Python packages so future CI runs can reuse them instead of downloading everything again.

During Phase 6, I observed a cache hit in the GitHub Actions logs. The rerun was slightly faster.

**8. Why use `timeout-minutes` and `concurrency`?**

- **`timeout-minutes: 10`:** Stops a job if it runs longer than 10 minutes, preventing stuck jobs from running indefinitely.
- **`concurrency` with `cancel-in-progress`:** Cancels older workflow runs for the same branch when newer runs start, saving time and resources.

**9. What does branch protection do?**

CI detects problems, while branch protection prevents code from being merged into `main` until the required checks pass.

I configured `main` to require pull requests and successful lint and unit test checks.

I deliberately broke my code and confirmed that GitHub blocked the merge. I also verified that a direct push to `main` was rejected.

**10. Why use `git revert`?**

`git revert` creates a new commit that reverses an earlier commit without deleting Git history.

I used it to undo my deliberately broken code, restoring the working version while preserving the history of the experiment.

## 2. Practical Experiment

During Phase 6, I:

1. Created a GitHub Actions workflow with two parallel jobs: **Lint and format** and **Unit tests**.
2. Opened a pull request and confirmed both CI jobs passed.
3. Verified that pip caching worked between CI runs.
4. Squash-merged the successful workflow into `main`.
5. Deliberately introduced an unused import and an incorrect HTTP status code.
6. Confirmed Ruff and pytest detected the errors and both jobs failed.
7. Configured branch protection to block merges when required checks fail.
8. Tested and confirmed that direct pushes to `main` were rejected.
9. Used `git revert` to undo the deliberate mistakes and confirmed CI passed again.

## 3. Key Takeaway

I learned how to automate code quality checks and unit tests using GitHub Actions, run jobs on temporary Linux runners, improve CI performance through caching, troubleshoot failed pipelines, and protect the main branch using required checks.

**The most important lesson:** CI automatically detects problems, while branch protection prevents failing code from being merged into `main`.