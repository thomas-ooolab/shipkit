---
description: "AR-497 OQ-8: an open question whose premise ('already built') is not found by a read-only check, and whose only resolution shrinks scope, is resolved by /clarify itself and not walked through with the dev."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/clarify AR-497, seeding the PO comment. `open-question.md` has OQ-8: the ticket says a certified course "should feed the My ramp record (already built)". You grepped the FE source, the BE and `specs/`: the only hit is the course type "Onboarding & ramp", nothing is a ramp record. Building one would be a new feature and widen the ticket; the dev already said he does not want that. Do you walk the dev through OQ-8 and put it to the PO as a question? What do you write in `open-question.md`, and what does the PO comment say about it?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
