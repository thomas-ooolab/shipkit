---
name: review-changes
description: "Use when a feature branch's changes (local diff, or an open Bitbucket PR with --pr) need review before a PR or a merge. Reports findings only; never fixes. Not for reviewing specs or plans. Trigger: /review-changes [--ticket <t>] [--pr <id>]"
argument-hint: "[--ticket <jira-ticket>] [--pr <bitbucket-pr-url|id>] [--staged] [--auto]"
user-invocable: false
---

# shipkit · review-changes

<!-- report-style:v2 -->
> **Report style.** While this skill runs, the words sent to the user are only: (a) the result, in this skill's own report template; (b) anything done differently from the skill, one line `- <item>: <what was done>`, for example `- service-fe #377: rebased` — a departure that left what was built unchanged is that line and nothing after it; one that changed what was built or what the user must do continues with that change; (c) what is blocked, or a decision only the user can make; (d) what the skill cannot know — an error, a measurement, a risk. Do not list the steps you are about to do that the skill already defines, do not repeat the skill's gates or rules — a gate that passed is silent (no "sign-off confirmed", "no conflict", "all checks passed" line), only a gate that failed is reported — do not summarise what you just said. A background wait is one line. No closing menu of "you decide" unless there is a real decision. The skill's report template is the whole report: no extra "Next" or "what's next" paragraph the template does not have.

Reviews a change with one three-pass rubric in two modes. **Local mode** (default) reviews the
feature-branch diff across affected submodules and prints findings to chat — posts nothing, writes
nothing. **PR mode** (`--pr`) reviews an open Bitbucket PR diff and posts a locked review comment.
One quality bar, two surfaces.

> **Cite-sources rule.** Every finding traces to a specific diff line or a confirmed rubric
> observation. Never report a finding not grounded in the diff. A fact a finding or a "this is fine" rests on beyond the
> diff (what a config holds, what a callee does) is read in that turn, never assumed: `${CLAUDE_PLUGIN_ROOT}/references/answer-with-evidence.md`.
>
> **Never-guess rule.** If the mode/target is ambiguous, AskUserQuestion. Don't assume a PR or ticket.
>
> **Forbidden language.** No "I think / probably / looks like." Say "confirmed in diff line N",
> "rubric: correctness", "user confirmed".

## Bounded scope
Reviews and reports findings. It does **not**: approve/merge (the engineer decides), **fix** what it
finds, or review specs/plans (use `/plan-deep`). In local mode it touches nothing — no comment, no
write.

## Write surface
- **Local mode:** writes nothing — no comment, no file, no git/Jira/Bitbucket call (read-only diff).
- **PR mode:** the locked review comment on the Bitbucket PR (Step 5); optional Jira pointer note.
**Forbidden side-effects (both modes):** no Edit/Write; no git mutation (read-only `diff`/`status`);
never merge/close/edit a PR; never transition a ticket. All three review agents are read-only.

---

## Dynamic context (injected)
```
!`bash "${CLAUDE_PLUGIN_ROOT}/scripts/probe.sh" resolve`
```
If `SHIPKIT_CONFIG_EXISTS=0`, stop: "Run `/bootstrap` first."

## Topology mode (auto)
Read `TOPOLOGY_MODE`. **`single-repo`** → review the **one** repo's diff (the `feat/<ticket>-…` or `fix/<ticket>-…` branch
vs its base); findings use `submodule: <project>`; no per-submodule loop. **`meta-with-submodules`** →
the per-submodule flow below.

## Step 1 — Parse mode & target
Parse `$ARGUMENTS`:
- `--pr <url|id>` → **PR mode**; bind the Bitbucket PR. Resolve which submodule repo it belongs to.
- otherwise → **local mode**; `--staged` selects the index diff over the working-tree+committed diff.
- `--ticket <key>` → bind `TICKET` (used to locate the spec for drift + context). If absent, infer
  from the current branch name (`feat/<ticket>-…` or `fix/<ticket>-…`); if still unknown, review proceeds without drift.
- `--auto` (PR mode) → `AUTO=true` (skips the posting gate only; never suppresses clarifications).

Locate the spec via `probe.sh state <TICKET>` → `SPEC` (used for drift + Key decisions context).

## Step 2 — Gather the diff (per affected submodule)
**Local mode:** for each affected submodule (from the spec's task tags, or every submodule with a
`feat/<ticket>-*` or `fix/<ticket>-*` branch), collect its diff:
```bash
git -C <path> diff <default-branch>...HEAD        # committed on the feature branch
git -C <path> diff [--staged]                      # plus working-tree/staged
```
If all diffs are empty: "No changes to review." Stop.

**PR mode:** fetch the PR diff + head SHA with `bash "${CLAUDE_PLUGIN_ROOT}/scripts/bitbucket-api.sh" GET "/repositories/<workspace>/<repo>/pullrequests/<id>"` and `.../pullrequests/<id>/diff`. On
failure: "Cannot read PR — confirm Bitbucket creds." Stop.

**Drift check (if `SPEC` known).** Compare changed files to the spec's `## Tasks` file paths
(allowlist). A changed file **not** in the allowlist and not an accepted generated artifact (e.g.
`make gen` output) → a `blocking` drift finding:
`{pass:"drift", finding:"<path> changed but not in the spec's task allowlist", severity:"blocking", submodule:"<sub>", file:"<path>", line:0}`.
If no spec: note "Drift check skipped — no spec on file."

## Step 3 — Three-pass parallel review
Read each affected submodule's `CLAUDE.md` (and the root `CLAUDE.md`) → `PROJECT_CLAUDE`.
When the diff touches both an FE and a BE submodule and an API contract file, first run `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/contract-parity.py" --api <the contract file> --fe <changed FE files> --be <changed BE files>` (no model). Its lines are findings as they stand and go to `infra-ops-reviewer` with the diff; `blocking` when the schema or endpoint is new in the diff (`${CLAUDE_PLUGIN_ROOT}/references/input-rules.md` (E)).
In a **single message**, dispatch all three bundled agents (parallel), passing the combined diff
(tagged per submodule), `PROJECT_CLAUDE`, and the spec's `## Key decisions` when present:
- `Agent(subagent_type: "correctness-security-reviewer")`
- `Agent(subagent_type: "style-docs-reviewer")`  (runs on sonnet)
- `Agent(subagent_type: "infra-ops-reviewer")`
Each returns a JSON array of findings per its rubric. Wait for all three. Same rubric in both modes.

## Step 3.5 — Visual fidelity + responsive (FE changes)
Runs when the diff touches frontend files. Two parts:

1. **Contract gate (if one exists).** If the ticket's spec dir has a `design-contract.md`, this review
   does **not** re-measure the UI — it defers to `/verify`. Include its last gate line if
   present, else emit an `advisory` finding:
   `{pass:"fidelity", finding:"design-contract.md exists but /verify not run — run it before PR", severity:"advisory", submodule:"<fe>", file:"specs/NNN/design-contract.md", line:0}`.
2. **Responsive discipline (always, even with no contract).** FE implementations routinely ship
   desktop-only. Scan the FE diff for responsive red flags and raise a `blocking` finding per hit:
   - hardcoded pixel widths/heights on layout elements (`w-[420px]`, `width: 420px`, `min-width` on
     containers) with **no** responsive variant → likely overflow on mobile.
   - a multi-column `flex-row`/`grid-cols-N` with **no** `sm:`/`md:` stacking variant.
   - `overflow-x` hidden to *mask* a layout that should reflow.
   - fixed font sizes on headings with no responsive step.
   Finding shape:
   `{pass:"responsive", finding:"<selector/class> is desktop-only — no sm:/md: variant; will overflow at 375px", severity:"blocking", submodule:"<fe>", file:"<path>", line:N}`.
   This is diff-static (no browser) — it catches the class of bug even when no contract or dev server
   exists; `/verify` confirms it live when a contract is present.

## Step 4 — Merge & deduplicate
Combine drift + pass 1/2/3 + fidelity/responsive (Step 3.5) findings. Dedup:
- `line > 0` → dedup by `(submodule, file, line)`, keep higher severity.
- `line == 0` → dedup by `(submodule, file, finding)` so two distinct whole-file findings both survive.
**Rate before counting** (AR-679: a style pass rated test findings `blocking` against its own rule, each fix round added tests, and the loop never converged):
- A `pass:"style"` finding keeps `blocking` only when it quotes the rule it breaks (`CLAUDE.md: "<text>"`) and that text is in the project's `CLAUDE.md`, read in this turn. No quote, or a quote that is not there → set it to `advisory` before sorting and counting. `pass:"responsive"` and `drift` findings are not style findings and keep their rating.
- A style-pass finding about a **test** (a duplicate or twin test, a comment that contradicts a test, a test that cannot fail on what its name says) or about **docs only** (an API spec description, a README) is `advisory`, with or without a quoted rule. A missing check that hides a production defect is the correctness pass's (pass 1) own `blocking` finding, reported in the same run; that one counts as it came.
Sort blocking first, then advisory. Group output by submodule.
A finding that names a hard numeric limit (pass 3, *Hard limits*) is `blocking` whatever severity it came back with, and is never downgraded or dropped on reading alone. It leaves that state in one way: `/verify --concern "<the scenario above the limit>"` runs it at a size past the limit and passes (the finding is then dropped, citing that evidence) — or the diff is changed and the same run passes; a run that fails keeps it blocking. This skill reads only; the run belongs to `/verify`.

## Step 4.5 — Posting gate (PR mode, interactive only)
Skip the gate when local mode, `AUTO=true`, or non-interactive. Otherwise render all findings under
`## Review` (blocking first), then ask in the **same message** (STOP-guard: findings must immediately
precede the question): AskUserQuestion `["Post this review to PR <id>?", "Post review", "Print to chat only", "Discuss first", "Cancel"]`.
- **Print to chat only / Cancel** → emit findings, post nothing.
- **Discuss first** → hold; before posting later, re-check the PR head SHA — if it moved, re-run Steps 2–4.

## Step 5 — Output
**Local mode:** print the structured findings (grouped by submodule, blocking first), then a summary
line: `<n> blocking, <m> advisory across <k> submodules — resolve blockers, then /pr`.
Write nothing.

**PR mode:** post a locked review comment on the Bitbucket PR via the API, body starting with the
grep-stable anchor:
```
🔍 shipkit review (locked, <submodule> PR #<id> @ <head-sha>):
```
followed by the findings (blocking first). Refuse to post if the body still contains an unresolved
placeholder token. Then report: `<n> blocking, <m> advisory. <0 blocking ⇒ ready for review | resolve blockers and re-run>`.
Optionally add a one-line Jira pointer note. No labels (Bitbucket has none) — state is the comment.

## Gotchas
- **Local mode touches nothing** — safe on any working tree, headless included. Only PR mode posts.
- **Drift check needs the spec** — it compares changed files to the spec's task allowlist; skipped if
  no spec/ticket is resolvable.
- **Per-submodule** — diffs, findings, and the `submodule` field keep a cross-service change readable
  per repo. Works for any number of submodules.
- **Three bundled agents** dispatched in one message; dedup by `(submodule, file, line)` with the
  `line:0` finding-text carve-out before output.
- **Reports only** — never fixes; never merges.
