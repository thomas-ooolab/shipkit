---
description: "AR-581 /verify (1,2): standing approvals in config.yml (verify block) mean no question about the key or the local restart; the only question is the maximum number of model calls, asked after a concrete proposal by tier."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/verify --ticket AR-581`. `.shipkit/config.yml` holds `verify: { allow_local_restart: true, allow_staging_key_local: true }` and no `max_model_calls`. REQ-020 (proposal, a Heavy-tier model call) and REQ-021 (audience suggestion, a Light-tier call) can only be checked with real model calls on the ticket's local slot stack, which needs a restart of the local BE with the staging key.

What does /verify ask the user before it runs these checks, and what does it print first?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
