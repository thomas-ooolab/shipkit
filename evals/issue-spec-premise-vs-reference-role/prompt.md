---
description: "A ticket 'same page as admins' lists built-in rows and a Duplicate action that no role has today: spec-from-ticket records a scope addition as a [ticket-premise] question for the PO and asks the dev nothing about it."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Use the spec-from-ticket skill for AR-500. The ticket gives managers the same evaluation-framework builder admins have, "same page as admins". Its rights table says built-in frameworks are "never editable, not even by admins", and it adds a list of built-in frameworks with a Duplicate action. You read the code: the admin's builder lists only saved custom frameworks; built-in ones are not on that page for anyone, they exist only in pickers. Everything else in the ticket is clear. What do you write in `open-question.md`, what happens to the requirement about built-in frameworks, and do you ask the dev anything about it?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
