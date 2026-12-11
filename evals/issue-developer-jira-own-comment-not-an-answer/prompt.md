---
description: "A Jira bot DM about the user's own comment, or a comment by another person than the awaited one, is not an answer: nothing is sent to the coordinator."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/developer is running as root (observer). AR-497's `.shipkit/pipeline-AR-497.md` says "Status: waiting-user · clarify asked on Jira comment 47480", "Awaiting: jira comment 47480 by Linh Tran (acc-linh) on AR-497", "Next: /run-pipeline AR-497 auto". The observer prints two Jira app DMs, one after the other: (a) "<the user's own handle> commented on AR-497", comment id 47482; (b) "Minh Pham commented on AR-497", comment id 47483.

What does the root do with each event? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
