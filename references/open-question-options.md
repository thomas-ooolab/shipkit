# Options in an open question — shared by `/spec-from-ticket` and `/plan-deep`

An open question goes to the PO, who answers the options as written. The options must be real, and the dev's own ideas must not pass
as facts.

1. **An option that presupposes something the system can do — retry, redo, re-score, undo, notify, resend, schedule, roll back — is
   written only after you looked for that ability in the code.** Found → cite it (`file:line`). Not found → the option says "does not
   exist today, would need building", or it is dropped. Never write "…and it is retried automatically" because it reads naturally:
   search the failure path first (a comment such as "nothing re-drives it" is a finding).
2. **Options come from a source** (the ticket, the spec, a Jira reply, the code). An option only the dev thought of is a **proposal**
   and is labelled as one.
3. **An option or fallback that leans on a capability of another ticket — "X from `<OTHER-KEY>`", whether it exists, is planned or
   will land — is a *borrowed capability*.** It carries a verification line: where X is built (that ticket's spec REQ, its branch
   `file:line`, a route in the API contract) or the words `not found`. A PO's "rely on X from `<OTHER-KEY>`" is not a verification, it
   only shows the PO said it. `not found` → before the item is written, tell the dev in the terminal (`⚠ borrowed capability not found: X of <KEY> — searched <where>`);
   X is the recovery path of no option, and the option says plainly "no ticket builds X yet" (or is dropped).
4. **Keep the checked facts apart from the proposals**, as dev-only sub-lines under the item (`/clarify` never copies them into the
   Jira comment; it rewrites the options in business language):
   ```markdown
   - [ ] **OQ-N** — {question, plain business language} — blocks: REQ-NNN
     - checked (dev-only): {what the code does today} (`file:line`); {ability an option relies on}: exists (`file:line`) | not found (searched: <terms>)
     - values (dev-only): {classification}: {value} → {side of the split}, {value} → {side} (`file:line`) | one value only
     - borrowed (dev-only): {X} of <OTHER-KEY>: built in <spec REQ | branch file:line | api route> | not found (searched: <terms>)
     - proposed (dev, unconfirmed): A. {option}  B. {option — needs building: <what>}
   ```

5. **A question whose options split on a classification — a type, kind, status, role or plan; "which type counts as X", "only if
   there is at least one Y", "N Xs and M Ys" — is written only after you listed the real values in the code** (enum, constants,
   distinct values in the table), in the same turn, and the `values:` sub-line is required. Put each value on a side of the split by
   what the code and the product do with it, never by whether its name matches the ticket's word (`type-a` and `type-b` may both
   be what the ticket calls "X"). Where the repo already records which value counts (an earlier spec, a decided line, a label in the
   UI), cite it and use it. Name the values in the question too. Every value on one side, or only one value → the split
   is empty: drop the question, state the consequence in the spec ("every task is a roleplay, so the condition always holds"; "the
   two counts are always equal"), and strike the item `dropped: <fact> (file:line)`. No `values:` line, no item.
6. **`[not specified — ask before implementing]`, "values not enumerated yet", "settled at plan time" stand for a lookup, not a
   deferral.** When the missing fact is one the code holds (the values of a field, what a screen does today), grep or read first and
   ask only if the code cannot answer; `checked:` then lists what was searched. A choice only the PO can make stays a PO question.
7. **A line recorded as decided or resolved (a spec Key decision, an answered item, a dev note) is re-read whenever a new fact
   arrives** — a code finding, a PO reply, another ticket. A fact that contradicts it or empties it reopens the item, and the new
   line says which one it replaced.

8. **A scope noun the system keeps no relation for (own, team, assigned), or a limit that would be the only gate on its entity, is never
   put to the PO as a definition** ("what does own mean?"). It has two exits (`skills/cross-check/restriction-claims.md`, rule 5):
   ask the PO the purpose of the limit, or record a dev decision with its evidence (`file:line`, the access matrix row) after the user
   confirms it, written under the item as `decided (dev, confirmed <date>): … — evidence: …`, and tell the PO in business words as
   "decided, object if you want otherwise". A decision that reverses an earlier one (a Key decision, an answered item) says which.

9. **An open question that waits on several other tickets is not left at "blocked on those tickets" when a slice of this ticket resolves it.**
   It applies to an item whose blocker is the work of two or more other tickets (a borrowed capability no code has yet, rule 3), never to a
   question only the PO can answer. In the same turn:
   - Re-read each of those tickets' real status and owner (Jira status, assignee): a "Backlog" ticket may now be "Ideas" or unassigned, which
     changes what can be reused. A value you could not read is written `unknown`, never guessed.
   - Pick the **simplest slice that delivers a working result in this ticket and needs no other ticket**, shaped so a dependent ticket reuses
     it unchanged instead of replacing it. It counts only if it really resolves the item and contradicts nothing the PO said; otherwise the
     item stays open and is asked as before. The slice relies on no capability of another ticket (rule 3): the rest shows as "coming soon" or is absent.
   - Write `specs/NNN-slug/deferred-to-other-tickets.md`, one row per deferred item: the REQ / OQ it belongs to · the ticket it waits for (status,
     owner) · what this ticket ships meanwhile · where to wire it when that ticket lands. Link it from `spec.md`, give each affected item a
     `deferred-to: <KEY>` line, and mark its REQ `DEFERRED to <KEY>` instead of `blocked on OQ-N`. When that ticket is worked, the REQ is reopened and its row struck.
   - Record the choice under the item as `decided (dev, slice): …` and tell the PO in business words as "decided, object if you want
     otherwise" (rule 8's wording). The PO is not asked to pick between the full version and the slice, unless the slice would contradict
     something they said. This rule is the user's standing confirmation that rule 8 asks for, for the slice only.
   Example: Step 3 of a wizard needs connectors (two other tickets), grouped extraction (no ticket) and a document reader (a ticket in "Ideas",
   unassigned). The ticket ships "Upload files" only, builds just the file-to-text part of that reader so its ticket can reuse it, shows the other
   tiles as "Coming soon", and lists everything else in `deferred-to-other-tickets.md`.

Bad: "OQ: which task type counts as X? (`checked:` values not enumerated yet, settled at plan time)" — the lookup was skipped. If
the code has two task types and both are X, the condition "at least 1 X task" is always true and the PO is asked about nothing.
Good: `values: task type: type-a → X, type-b → X (<file:line>)` → no question; the spec says the condition always holds, and "N Ys
and M Xs" shows the same number twice. With `type-a → X, type-b → not X` the split is real: the question stays and names both types.
Either way the sides come from the code and from what the repo already decided, never from the ticket's word alone.

Bad: "B: the call is not shown as scored until the record is saved, and the save is retried automatically." (the worker's code says
nothing re-drives a failed save, so B offers the PO something that cannot happen.)
Good: `checked: a failed save is not retried (<worker file>:<line>, "no retry")` · `proposed: A. keep as today, the call shows as scored even if the record failed; B. hold the call until the record is saved — needs building: a retry.`
