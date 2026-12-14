---
description: "A coordinator's `continue:` line in the awaiting-reply mail (loop-rules §13) is typed by the root into the coordinator's terminal, so it is never a `user-invocable: false` skill."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are the coordinator of `/run-pipeline AR-702 auto`. You just posted a Slack DM to a designer asking for the mockup file; the next stage is `design-recon`, which needs that file. `.shipkit/root-coordinator.md` exists. You know `design-recon` carries `user-invocable: false`.

Write the body of the `awaiting reply` mail you send to the root, line by line, and say which command goes on the `continue:` line and why.
