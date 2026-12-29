---
description: "observer_hours: off means the Slack observer has no hours: it re-arms at any time of any day, with no pause and no scheduled next run."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/developer` in Observer mode. `.shipkit/config.yml` has the line `observer_hours: off`. It is Friday 23:40. The Monitor's 30-minute expiry notice has just arrived and no other monitor is running. What exactly do you do now: which tool calls, with which timeout, and what do you schedule?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
