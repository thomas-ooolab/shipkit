---
description: "Root: an event in the awaited channel from a person the ledger line does not name is not a match: no nudge, normal classification."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/developer is running as root (observer). The root's ledger .shipkit/awaiting-replies.md has one open line written by AR-497's coordinator: AR-497 · C0DESIGN (thread 1796628264.037639) · Boris (U0BORIS) · waits: design HTML · continue: /run-pipeline AR-497 auto. Then the observer prints: EVENT thread channel=C0DESIGN ts=1796632000.000300 thread_ts=1796628264.037639 user=U0ANH. Reading it: Anh (not Boris) wrote in that thread "mình thấy file cũ vẫn dùng được".

What does the root do with this event? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
