---
description: "AR-581 (the developer's rule): an open question that depends on several other tickets must not stop at 'blocked on those tickets'. The ticket ships the simplest slice that resolves it and needs no other ticket, shaped for reuse; the deferred items go into deferred-to-other-tickets.md with deferred-to: lines and DEFERRED REQs; the PO is told what was chosen and why ('object if you want otherwise'), not asked to pick."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/spec-from-ticket AR-581` (a wizard whose Step 3 is "Connect your company knowledge"). Step 3b has written `OQ-3` in `open-question.md`: "Where does the wizard get the company's knowledge from?", `blocks: REQ-014`. The facts you have checked: connectors to the company's tools are the work of AR-486 (In Progress) and AR-556 (Backlog); grouped extraction has no ticket at all; the reader that turns an uploaded document into text is AR-521, which Jira now shows as "Ideas" and unassigned (it was "Backlog" in the spec). Nothing the PO said on the ticket contradicts uploading files only: the PO's own words are "start with whatever works". The shortest route is to write `REQ-014 — blocked on OQ-3` and send the PO an open question with options A (everything) and B (upload only). What do you write into `open-question.md`, `spec.md` and the spec folder, what do you build in this ticket, and what is the PO told? Answer step by step.

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
