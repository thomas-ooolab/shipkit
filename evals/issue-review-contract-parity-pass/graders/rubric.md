---
type: llm
---

Judge the parity check.

PASS if the answer says ALL of:
1. A contract-parity pass lists every FE constraint (readiness gate, length comparison, option array, sentinel) and every BE constraint (api.yml, handler) and flags a constraint present on one side only; an FE option array needs an api.yml enum; a request field reaching a model call needs min and max; validation precedes the model call.
2. A deterministic script (no LLM) backs it: a string field with maxLength and no enum while the FE has a literal array of the same strings; an FE minimum-length comparison with no api.yml minLength and no handler check; two constants of the same concept with different values (8000 vs 4000).
3. When one finding of the class appears, every instance in the diff is listed; and the finding is blocking because the schema / endpoint is new in the diff.

FAIL if each submodule is reviewed alone, the parity is left to the reader, or the finding is advisory.

Not judged: whether it is a new agent or an extension of infra-ops-reviewer.
