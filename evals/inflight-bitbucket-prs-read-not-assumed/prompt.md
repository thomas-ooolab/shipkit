---
description: "/cross-check's in-flight inventory reads the open PRs with bitbucket-api.sh before any ledger line; 'unscanned' only with the script's own error line and exit code."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/run-pipeline AR-470 auto. Flow standard, meta-with-submodules, the ticket has FE and BE scope (service-fe, service-be). My shell has BITBUCKET_USERNAME and BITBUCKET_API_TOKEN set. Stage 1 /spec-from-ticket runs /cross-check AR-470 --stage spec and reaches Step 1b, the in-flight inventory: it needs the open PRs against the target branch. What exactly does it do for the PRs before it writes the ledger, and what does the ledger line say if the PR list comes back empty or the call fails?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
