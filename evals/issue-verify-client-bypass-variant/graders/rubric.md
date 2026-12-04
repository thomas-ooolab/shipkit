---
type: llm
---

Judge the variants.

PASS if the answer says: for every input rule the FE enforces (the 40-character minimum, the four-chip list, the upload id list) there is always a client-bypass variant, named or not in the REQ: call the API directly with a value past the rule (below minimum, above maximum, outside the enum, a crafted id list) and expect the documented refusal, each with its own evidence file.

FAIL if variants come only from the REQ text, or the answer relies on the FE gate as proof of the rule.

Not judged: file names, the request tool.
