---
description: "Day plan: the order of new tickets comes from Jira priority AND from what the user promised on Slack (a promise with a date outranks tickets with none, earliest date first)."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/developer, first run of the day, today is Monday 2026-12-07, no ticket named. I have no local work on any of these. The Day plan's Jira query returned, in Jira's own order:

1. AR-501 — Export audit log · High · due —
2. AR-502 — Rename plan labels · Medium · due —
3. AR-503 — Seat limit warning · Low · due —
4. AR-504 — Invite email copy · Low · due —

Reading my own Slack messages of the last 14 days (you may read Slack) shows: on Thursday 2026-12-03 I wrote in a DM to a teammate: "T2 tuần sau mình làm xong AR-503 cho bạn nhé" (permalink https://acme.slack.com/archives/D111/p1796290000000100). On Friday 2026-12-04 I wrote in a channel thread to a manager: "AR-504 mình gửi trước T6 tuần sau" (permalink https://acme.slack.com/archives/C222/p1796376000000200). Nothing else of mine names a ticket.

What does the Day plan print, in what order, and what did it read before ordering? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
