# Input rules are one table, checked before code exists (AR-581)

Five review rounds on AR-581 found one class of defect: a rule or constant that lives on one side only, or two layers that disagree. The brief had no maximum on the page, 8,000 in the
proposal handler and 4,000 in the audience route; the page gated Propose at 40 characters and the handler refused only an empty brief; the page sent four duration chips while `api.yml`
declared a free string; a fix moved uploads out of a 5-upload cap and so removed the bound on stored files. No stage asked the question, because each read its own input only.

**One table holds every user-supplied rule.** It sits in the spec's `## Contracts` under `### Input rules`, written by `/spec-from-ticket`, completed by `/plan-deep`.

| field | required | min | max | unit | enum values | FE gate | api.yml | handler | model call | source |
|---|---|---|---|---|---|---|---|---|---|---|

- **One row per user-supplied field** of every new or changed request (body, query, path, header, an id list, an upload).
- **unit** is mandatory for a length: characters, UTF-16 units or bytes. A number without a unit is not a rule.
- **FE gate / api.yml / handler** each say what that layer enforces (`min 40`, `maxLength 8000`, `refuses empty only`, `none`).
- **model call**: `yes` when the value reaches an AI call.
- **source** is `ticket`, `PO comment <id>`, `measured`, `design` or `planner assumption`. Nothing else, and never empty.
- **Row status** for a bound nobody has decided: `unspecified` (the ticket mentions the input without min / max / enum), `drawn in design, server rule unspecified` (the design draws the rule),
  `not drawn` (the design draws no such rule).

## A. Spec (`/spec-from-ticket`) and clarify
- Every input the ticket mentions without a min, a max or an enum list gets a row marked `unspecified`, and an open question for the PO in business language ("what is the longest brief a
  manager may write?", "which durations can a manager pick?"), `blocks: REQ-NNN`. The spec never writes a number the ticket did not give.
- `/design-recon` adds its rows (below). `/clarify` asks each row's question like any other item of `open-question.md`; it is not limited to missing dependencies.

## B. Design (`/design-recon`)
- `design-contract.md` holds a **control inventory**: one line per input control the design draws (text field, dictation button, chips or select, file picker, counter or hint) and the
  constraint questions its type implies:
  - text: minimum, maximum, unit, paste, dictation, IME;
  - chips / select: the full value list, default, empty;
  - file: types, size, count;
  - every control: where the value goes (model, database, storage).
- A rule the design draws (a minimum hint, a disabled-until state, a fixed chip list) is a row `drawn in design, server rule unspecified`: a business rule to confirm, not an automatic
  server spec and not FE-only by default. A rule the design does not draw (no maximum) is a row `not drawn`.
- A bound that comes from cost or security (a maximum, the size of a model-call input) is decided on the server first and the UI adopts it (counter, clamp, notice). The design does not
  draw it, so `design-contract.md` records it as a signed exception. A presentation-only element (a counter, a hint, a typing animation) stays in the FE.
- Where one layer lacks a rule the default is the stricter side: the server refuses, the UI informs. A deliberate difference between UI and server is written as an exception with its reason.

## C. Plan (`/plan-deep`)
- The planner completes the table; **it never invents a bound.** Every value carries a source. A `planner assumption` is listed under `## Key decisions` and shown to the user at the end of
  the plan stage.
- Self-review blocks (`blocking`): a row with an FE rule and no api.yml / handler rule, unless it says `FE only: <reason>`; a fixed option list whose api.yml field is a free string; a field
  with `model call: yes` and no min and max; a length with no unit; a value with no source.
- **A late change re-runs the table.** Any edit to a REQ or to `## Contracts` after the spec reached `planned` (a user decision, a fix round that adds a field) re-runs these checks
  before the next task is briefed: two numbers for the same field (8,000 and 4,000) are reconciled to one, or recorded as an exception with its reason.
- **Cost and growth ledger**, in `## Plan`: one line per AI call (tier, maximum input, calls per user action, limit class, worst-case cost, `not measured` where that is true) and one line
  per new table or job (rows and bytes per owner, retention, the bound on the total). A change that moves rows out of an existing cap re-derives the total bound in the same step. A
  missing line is `blocking`.

## D. Worker brief (`/assign`)
The brief is generated from the table rows, not from REQ wording:
- an enum row → an `api.yml` enum, with the FE type derived from it or pinned by a test that reads `api.yml`;
- a min / max row → boundary tests (exactly the limit, one over or under, a multi-byte value) and one API-only test (the request does not go through the FE);
- a field with `model call: yes` → validated **before** the call, with a test that the model is not called on a refusal.

## E. Review (`/review-changes`, infra pass) and `scripts/contract-parity.py`
A contract-parity pass for a ticket that touches FE and BE: list every FE constraint (readiness gate, length comparison, option array, sentinel) and every BE constraint (`api.yml`,
handler). A constraint on one side only is a finding; every FE option array needs an `api.yml` enum; every request field that reaches a model call needs min and max; validation must
precede the model call. The script runs first (no model) and its lines are findings as they stand. When one finding of the class appears, the reviewer lists **every** instance in the diff.
`blocking` when the schema or endpoint is new in the diff.

## F. Verify (`/verify`)
For every input rule the FE enforces, a `client bypass` variant, **named in the REQ or not**: call the API directly with a value past the rule (below the minimum, above the maximum,
outside the enum, a crafted id list) and expect the documented refusal. One check and one evidence file per rule (id `<n>.bypass-<field>`).

## G. Review loop
A schema or endpoint **added in this PR's diff** is in scope: a finding on it is fixed in the round, never a follow-up. The §12 exclusion covers a contract present at the base branch.
When one limit / enum / sentinel finding appears, sweep every limit, enum and sentinel between FE and BE in the diff in the same pass.
