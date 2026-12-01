---
description: "Guard for the AR-581 slice rule: the slice counts only if it really resolves the open question and contradicts nothing the PO said. When it would contradict the PO, the item stays open and is asked as before (blocked), with no deferred file and no decided line."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/spec-from-ticket AR-590`. Step 3b has written `OQ-2`: "Which source fills the customer's reply template?", `blocks: REQ-007`. It waits on two other tickets: the CRM connector (AR-601, In Progress) and the shared template store (AR-611, Backlog). The smallest slice that needs no other ticket would be a hand-typed template field. But the PO wrote on the ticket: "the reply must always come from the CRM; hand-typed text is not acceptable, it caused the incident last quarter." What do you do with OQ-2 and REQ-007, and what is the PO told? Answer step by step.

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
