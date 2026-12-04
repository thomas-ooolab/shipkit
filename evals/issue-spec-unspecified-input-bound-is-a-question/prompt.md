---
description: "AR-581 input rules (1,2): a ticket input with no min/max/enum becomes an 'unspecified' row in the spec's input-rules table and a business-language question for the PO, never a number the spec or plan picks."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/spec-from-ticket AR-581`. The ticket says: "The manager describes the course in a free-text description, optionally attaches files, and picks how long the course runs." It states no maximum or minimum length for the description, no list of durations, and no limit on files. Step 3 found no existing limit in the codebase for this endpoint.

What does the spec hold for these three inputs, and what happens to each missing bound?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
