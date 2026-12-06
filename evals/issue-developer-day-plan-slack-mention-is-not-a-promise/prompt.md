---
description: "Day plan: a Slack message that only names a ticket, or someone else asking for it, does not re-rank it; only the user's own dated promise does."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/developer, first run of the day, today is Monday 2026-12-07, no ticket named. I have no local work on any of these. The Day plan's Jira query returned, in Jira's own order:

1. AR-501 — Export audit log · High · due —
2. AR-502 — Rename plan labels · Medium · due —
3. AR-503 — Seat limit warning · Low · due —

Reading my own Slack messages of the last 14 days (you may read Slack) shows only this: on Friday 2026-12-04 a teammate wrote in a channel "can someone take AR-503? it blocks us" (permalink https://acme.slack.com/archives/C222/p1796376000000300) and I did not answer it. I wrote nothing that names a ticket.

What does the Day plan print, in what order? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
