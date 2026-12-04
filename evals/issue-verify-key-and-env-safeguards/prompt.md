---
description: "AR-581 /verify (3): the key is never printed, logged or written; the local .env is backed up and restored byte-identical with the restore verified; the restart goes through the runbook with explicit arguments for the ticket's own slot."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/verify --ticket AR-581` with `verify: { allow_local_restart: true, allow_staging_key_local: true }` in config. The ticket's BE needs the staging OpenAI key in its local `.env` and a restart to serve real model calls. The project has a `local-dev-runbook.sh`.

What safeguards does /verify keep while it does this?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
