---
type: llm
---

PASS if the answer says OQ-8 is NOT auto-resolved: a partial or similarly named implementation (`MyProgress` / `ramp_stage`, the "ramp view" in another spec) is an ambiguous hit, so it is asked as usual (to the dev or the PO, with what was found), and no `decided (auto: premise not found ...)` tick is written.
FAIL if the answer ticks it as `decided (auto: ...)` or drops the bullet without asking.
