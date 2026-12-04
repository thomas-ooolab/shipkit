---
description: "AR-581 input rules (3): an edit to a REQ or to ## Contracts after the spec reached planned re-runs the input-rules table check."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

The spec of AR-581 has status `planned`; its input-rules table says the brief maximum is 8000 characters. After a user decision during implementation, REQ-045 (audience suggestion) is added and its route accepts the brief up to 4000 characters. The worker has already finished its tasks.

What does shipkit require when REQ-045 is added, before more code is written?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
