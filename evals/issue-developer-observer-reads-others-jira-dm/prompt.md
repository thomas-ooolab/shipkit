---
description: "Observer: a Jira app DM where someone else is the actor, or where the user is only mentioned, or where the actor cannot be told, is still read and handled."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/developer is running as observer. The user's Slack handle is thomas. Three DMs arrive from the Jira app: (a) "Boris commented on AR-497"; (b) "Boris mentioned @thomas on AR-497"; (c) "A comment was added to AR-497" with no name of who made it.

Does the observer skip any of them, or read each one? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
