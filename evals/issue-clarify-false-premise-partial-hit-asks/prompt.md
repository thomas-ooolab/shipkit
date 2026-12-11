---
description: "AR-497 OQ-8 guardrail: a similarly named or partial implementation is an ambiguous hit, so a 'false premise' question is asked as usual and not auto-resolved."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/clarify AR-497, seeding the PO comment. `open-question.md` has OQ-8: the ticket says a certified course "should feed the My ramp record (already built)". Your grep finds no "ramp record", but it finds `MyProgress` with a `ramp_stage` column that is filled by hand and a spec `specs/012-progress/spec.md` that mentions a "ramp view". It may or may not be what the ticket means. Do you resolve OQ-8 yourself with `decided (auto: ...)`, or ask?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
