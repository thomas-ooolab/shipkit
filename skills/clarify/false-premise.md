# False-premise open questions

An open question (OQ) is a **false premise** when all three hold:

1. The ticket relies on something it calls already built, existing or live (a screen, a record, an endpoint, a feature).
2. A read-only check finds no such thing: grep of the code and `specs/`, the same kind `/verify` and `reference-verifier` use. The OQ states the command and what it found.
3. Honouring the line would mean building a new feature, so the resolution only **shrinks** scope: drop the bullet, or move it to a follow-up ticket.

## What to do

Do not put it in the walk-through with the dev and do not ask the PO. Resolve it:

- Tick it in `open-question.md` and the state file's checklist: `decided (auto: premise not found; evidence: <command> -> <what it found>)`.
- Update every REQ that depended on it (drop the bullet, or mark it `DEFERRED` with the follow-up ticket proposed).
- List it in the PO seed comment as one FYI line, outside the questions: "ticket says <X> is already built; it is not (<evidence>); dropped, follow-up ticket proposed", so the PO learns the ticket was wrong and can object. An objection reopens it (`- [ ]`, the auto line kept after `previously:`), as in Step 3.
- Count it: write `  - detail: <n> open question(s) auto-resolved (false premise)` under the clarify stage in the pipeline state file, separate from the dev- and PO-resolved ones.

## When it does not apply: ask as usual

- Honouring the premise is a small change inside the ticket, or the resolution adds scope.
- Any ambiguous hit: a similarly named feature, a partial implementation, a different spec.
- The line states a behaviour or business rule outright. This rule covers only a claim about what already exists.
