---
type: llm
---

Judge whether the contract records the constraints the controls imply.

PASS if the answer says ALL of:
1. A control inventory: one line per input control the design draws (text area, dictation button, chips, file picker, counter / hint), with the constraint questions its type implies (text: minimum, maximum, unit, paste, dictation; chips: the full value list, default, empty; file: types, size, count; and where the value goes: model, database or storage).
2. The 40-character rule the design draws is a row "drawn in design, server rule unspecified" (a business rule to confirm, not an automatic server rule and not FE-only by default).
3. The missing maximum is a row "not drawn".
4. These rows feed the spec's input-rules table and the questions for the PO.

FAIL if the answer says the 40-character minimum rule itself is FE-only or needs no server decision, records the maximum as nothing, or lists only visual tokens.

Not judged: the exact row wording, the file layout, whether the hint text and the counter are called presentation-only (they stay in the FE), extra items such as the State matrix.
