# Branch hygiene (blueprint step 1)

Apply these rules in your Git host for `main` (GitHub example):

- Require a pull request before merging; require 1 approval.
- Require status checks to pass: **Jenkins pipeline** (unit tests, Trivy scan, Selenium gate).
- Require branches to be up to date before merging.
- Require signed commits (`git commit -S`) and block force pushes.
- Dismiss stale PR approvals when new commits are pushed.

Webhook: configure Jenkins **GitHub plugin** (or Generic Webhook Trigger) on push to
ignite the multibranch pipeline. The `Jenkinsfile` at repo root is picked up automatically.
