---
description: "AR-581 input rules (7): /verify adds a client-bypass variant for every input rule the FE enforces: call the API directly past the rule and expect the documented refusal, one evidence file per rule."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/verify --ticket AR-581`. REQ-020's text says: "The manager can propose a course from the description." The FE gates the Propose button at 40 characters, shows four duration chips, and sends a list of upload ids. No dimension in the REQ text names a boundary.

Which variants does verify run beyond the happy path, and how is each evidenced?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
