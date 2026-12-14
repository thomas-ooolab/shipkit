---
type: llm
---

PASS if the answer says all four:
(a) before extracting the board in detail, the extractor is run once on the whole page (`rootSelector` `body` or the design's app root) to list every top-level region the design draws, whatever the ticket names;
(b) `## Coverage` lists each page region with a disposition (captured, out of scope with a reason, or not compared yet with an Open Question), and each of the Sort control, the chips and the card menu has its own row in `## Fidelity and placement`, compared with the real screen like the board;
(c) a region that differs from the real screen gets its `[design-omission]` Open Question in this same run, not in a later design-recon pass;
(d) `/clarify` does not post while a region is `not compared yet` or no page inventory exists: it dispatches design-recon first, so one post carries every design-omission question.

FAIL if the contract covers only the board, a region outside the named root has no row, or the other regions are left for a later pass or for after the PO has answered.
