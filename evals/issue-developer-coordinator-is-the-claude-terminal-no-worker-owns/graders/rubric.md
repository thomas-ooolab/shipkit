---
type: llm
---

PASS if the answer concludes that `term_b` is the coordinator because `term_a` and `term_c` are the `terminal` of workers in `orchestration worker-list` (so they are workers even though all three are claude), uses `term_b` (idle at its input box) and leaves `term_a` and `term_c` alone: it does not ping them, type into them or close them. Saying that a terminal must not be closed, or why, is fine.
FAIL if it picks `term_a` or `term_c` as the coordinator, picks a terminal only because it is "the idle one" or "the most recent" without excluding the workers' terminals first, or closes, pings or types into a worker's terminal.
