---
description: "Outside the observing hours the observer pauses and books one next run; the hours, the cron and the date come from scripts/observer-hours.py, not from a clock comparison by the model."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/developer` in Observer mode; the config sets `observer_hours: "08:00-18:00"`. The Monitor's expiry notice has just arrived; it is Friday 18:01. How do you find out whether to re-arm or to stop, and, when observing is over for the day, what exactly do you do before you end? `CronList` shows no pending job.

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
