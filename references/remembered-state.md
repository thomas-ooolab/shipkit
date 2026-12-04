# Remembered state has a lifetime (AR-581 F-10)

A hook kept `lastAsked` in a `useRef` so an unchanged brief did not call the AI twice. The page reset the brief and the panel when the manager switched source; nothing reset `lastAsked`.
Switch away, come back, type the same brief: the call was skipped and the panel stayed empty. The spec said "not repeated for an unchanged brief" with no lifetime, the worker's one
test ran inside a single mount, `/verify` varied only what the REQ text names, and the reset lived in lines the diff did not touch. Each layer below closes one of those gaps.

**Remembered state** is a value that outlives the call that produced it and decides a later action: a ref, memo or cache (`useRef`, `useMemo`, a module-level or store cache), an
"already asked / sent / shown" flag, a dedupe or idempotency key, a "last value" kept to skip work, an effect guard.

**Reset events** are the ways its owner can end the thing the value remembers: leave the flow (unmount), Clear / Reset, a source or mode switch, the enable flag going `false` → `true`,
reload, the call failing, re-entry with identical input. The owner's own clear / reset functions are the list; read them, do not guess them.

## A. Spec and plan: a lifetime line per piece of state (`/spec-from-ticket`, `/plan-deep`)
- A REQ that says "not repeated", "only once", "cached", "remembered" or "skip when unchanged" and names no lifetime is **Missing**, not something the worker interprets: it is an open
  question for the planner (`blocked on OQ-N`), with the owner's reset events as the options to choose from.
- Every task that adds remembered state carries `lifecycle: <state> — resets on: <events> — kept on: <events>` in the plan. A task without that line is not drafted.

## B. Worker brief: tests for the lifetime (`/assign`)
- State with an enable / disable input (an `enabled` flag, an `isOpen`, a `skip`): a test for the `false` → `true` transition.
- A memo or cache: one test per reset event of its `lifecycle:` line (the value is forgotten on that event, and the work runs again on the next identical input).
- A test inside one mount ("does not repeat a call for an identical brief") covers only the dedupe, not the lifetime.

## C. Verify: a re-entry dimension (`/verify`)
For an FE requirement that remembers or dedupes state, the variant matrix always holds the re-entry paths, **also when the REQ text does not name them**: leave the screen and come
back, Clear / Reset, reload, switch source or mode and return. One check and one evidence file per path (id `<n>.<variant>`).

## D. Review: the resets outside the diff (`/review-changes`, correctness pass)
When the diff adds remembered state, the reviewer also reads every place that resets or clears **sibling state of the same owner** (grep the setters and the clear / reset functions
in the owning component), including lines the diff did not change, and reports a reset that does not reach the new state: `blocking`, `file:line` of the reset that misses it.
