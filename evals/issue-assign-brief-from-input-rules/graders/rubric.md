---
type: llm
---

Judge the brief against the table rows.

PASS if the answer says ALL of:
1. answers.time: an api.yml enum with the FE type derived from it or pinned by a test that reads api.yml.
2. brief min / max: boundary tests (exactly the limit, one over / under, a multi-byte value) and one test that calls the API directly (not through the FE).
3. brief flows into a model call: validated BEFORE the call, and a test proves the model is not called when the input is refused.

FAIL if the brief follows only the REQ text, or misses any of 1-3.

Not judged: test names, the framework.
