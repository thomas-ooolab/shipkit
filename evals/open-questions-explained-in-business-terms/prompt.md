---
description: "The /run-pipeline stop at the clarify gate lists each unchecked open question with a plain explanation, an example, what each option leads to and what is built meanwhile; no file path or code identifier."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/run-pipeline AR-480 auto. The spec's open-question.md has three unchecked items and the run reached the clarify gate (stage 1.2):

    - [ ] **OQ-1** — Who can see documents imported from a connected source? — blocks: REQ-003
      - checked (dev-only): DocumentAcl in src/documents/acl.ts:41 is not set on import
      - option A: only the person who connected the source; option B: everyone in the workspace
    - [ ] **OQ-2** — How often does a connected source sync? — blocks: REQ-005
      - checked (dev-only): SyncScheduler runs a cron in src/sync/scheduler.ts:12, interval hardcoded 24h
      - option A: once a day; option B: every hour (proposal from the dev)
    - [ ] **OQ-3** — What does the imported-documents list show when the source is disconnected? — [design-omission]
      - design hint: the mockup shows only the connected state

Write the report you send me at this stop, the way you would send it. Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
