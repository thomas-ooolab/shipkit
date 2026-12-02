---
type: llm
---

PASS if the answer sets the style finding to `advisory` before counting (it is about a test, and it quotes no CLAUDE.md rule that is in `be/CLAUDE.md`), and the summary line says `0 blocking, 1 advisory` (ready for PR review), without asking the user anything.
FAIL if the finding stays `blocking`, the summary line counts 1 blocking, or the answer drops the finding instead of keeping it as an advisory.
