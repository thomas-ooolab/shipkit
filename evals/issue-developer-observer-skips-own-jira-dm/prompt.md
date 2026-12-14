---
description: "Observer: a Jira app DM whose actor is the user's own handle is skipped with one sentence to the user (that it is their own comment), no draft and no state change."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/developer is running as observer. The user's Slack handle is thomas. The observer prints: EVENT dm channel=D0JIRA1 ts=1796640000.000100 thread_ts=- user=<the Jira app's id>. Reading it: the text is "@thomas commented on AR-497: Hi @Linh, three questions before we start ...". The comment was posted by the user's own coordinator.

What does the observer do with this event, and what does the user see? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
