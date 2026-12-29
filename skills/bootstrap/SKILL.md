---
name: bootstrap
description: "Use when a project has no .shipkit/config.yml yet (first time using shipkit in a repo), or its submodule topology, remote or spec layout changed and the config must be re-derived or audited. Not for app dependencies or CLAUDE.md. Trigger: /bootstrap [--dry-run | audit]"
argument-hint: "[--dry-run | audit]"
---

# shipkit · bootstrap

<!-- report-style:v2 -->
> **Report style.** While this skill runs, the words sent to the user are only: (a) the result, in this skill's own report template; (b) anything done differently from the skill, one line `- <item>: <what was done>`, for example `- service-fe #377: rebased` — a departure that left what was built unchanged is that line and nothing after it; one that changed what was built or what the user must do continues with that change; (c) what is blocked, or a decision only the user can make; (d) what the skill cannot know — an error, a measurement, a risk. Do not list the steps you are about to do that the skill already defines, do not repeat the skill's gates or rules — a gate that passed is silent (no "sign-off confirmed", "no conflict", "all checks passed" line), only a gate that failed is reported — do not summarise what you just said. A background wait is one line. No closing menu of "you decide" unless there is a real decision. The skill's report template is the whole report: no extra "Next" or "what's next" paragraph the template does not have.

Set up shipkit for **this** project by writing one file — `.shipkit/config.yml`. Everything else
(commands, templates) lives in the plugin. This is the only per-project state.

> **Never-guess rule.** Detection traces only to files confirmed present in the probe output below
> (`.gitmodules`, manifests, `specs/`). Never infer a stack or submodule from the repo name or
> README. If something isn't in the probe output, it isn't detected — take it from the *Candidate
> sources* in Step 3 (name the source in the report); ask via AskUserQuestion only when none has it.
>
> **No confirmation gate.** Write `.shipkit/config.yml` directly, then print what was written
> (Step 7). The backup in Step 6 is the safety net.
>
> **Forbidden language.** Don't say "I think / probably / looks like." Say "detected via
> `.gitmodules`", "confirmed in probe output", or "user confirmed."

## Bounded scope
Bootstrap configures shipkit's SDD workflow only. It does **not**: install dependencies, run tests,
scaffold app code, write `.lsp.json` / format hooks, or rewrite `CLAUDE.md`. It reads `CLAUDE.md`
for routing context but never overwrites it. Besides the config, its one other write is the `outputStyle`
key of this project's `.claude/settings.local.json` (Step 6), and only when no style is chosen yet.

---

## Dynamic context (injected at invocation)

```
!`bash "${CLAUDE_PLUGIN_ROOT}/scripts/probe.sh" topology`
!`bash "${CLAUDE_PLUGIN_ROOT}/scripts/probe.sh" remote`
!`bash "${CLAUDE_PLUGIN_ROOT}/scripts/probe.sh" spec`
!`bash "${CLAUDE_PLUGIN_ROOT}/scripts/probe.sh" config`
!`bash "${CLAUDE_PLUGIN_ROOT}/scripts/probe.sh" context`
```

## Step 1 — Read the topology (no guessing)

From the probe output, establish:
- **Submodules** — every `- path=… branch=… stack=…` line. Each becomes one entry. The submodule
  count is whatever the probe reports — do **not** assume a fixed set.
- **Single-repo fallback** — if `GITMODULES_EXISTS=0`, there are no submodules; use `ROOT_STACK`
  and write a single-target config (the pipeline operates on the one repo).
- **Remote** — `REMOTE_HOST` + `REMOTE_WORKSPACE` (Bitbucket expected; GitHub/GitLab also fine).
- **Spec layout** — `SPEC_DIR`, `NEXT_SPEC`, `ZERO_PAD`.
- **Existing config** — if `SHIPKIT_CONFIG_EXISTS=1`, this is a re-run: diff against the shown
  contents, don't blindly replace.

If the probe shows `unknown` for a submodule's stack (e.g. its dir is empty in a fresh worktree), use
the stack the *Candidate sources* (Step 3) name for that submodule — no question. Ask only when
none does.

## Step 2 — Derive scope-detection signals per stack

shipkit detects which submodules a ticket touches using keywords. Derive the keyword set **from
each submodule's detected stack**, not from fixed service names:

| Detected stack | Default scope signals |
|---|---|
| `nextjs` | ui, page, component, chart, dialog, bff, `src/app/api`, tanstack, middleware, cookie |
| `react` | ui, page, component, view, route, hook, store, state, api client, style, layout |
| `node` | endpoint, handler, route, service, queue, worker |
| `go` | endpoint, API contract file (`api.yml` / proto), migration, schema, orm, handler, repository, jwt |
| `python` | endpoint, handler, model, migration (alembic/django), celery, worker, fastapi, gunicorn, pipeline |
| `flutter` | screen, widget, navigation, state, provider/bloc, platform channel, build |
| `rust` / `java` / `ruby` / `php` | endpoint, service, handler, migration (adjust per project) |

Map each submodule → its signals. The user can edit these after.

## Step 3 — Infer per-submodule defaults
- **suffix** — derive from the submodule name's trailing token (`…-be`→`-be`, `…-worker`→`-worker`,
  `…-fe` or a `nextjs` frontend→`-fe`). If ambiguous, ask.
- **branch** — default `staging` (matches `pr_target: staging`). An earlier config's `branch` for that
  submodule (Candidate sources, below) wins over the default; use the probe's branch only if the user
  says a submodule tracks something else.
- **staging_only** — always `true` for every submodule (nothing PRs to `main` until the user flips it).
  No question, and no candidate source overrides it — an earlier config's `false` is not reused.
- **Jira** — base URL + project key can't be probed: take them from the *Candidate sources*, no
  confirmation. Ask only when none has them.

**Candidate sources** — for any value the probe can't give (Jira `base_url` / `project_key`, an
undetected stack). Always read **all four**, even when an earlier config already has the value —
never stop at the first hit — and count how often each candidate appears; the **most frequent** wins,
a tie goes to the most recent (file mtime, commit date, memory/observation date). Report every source's
count, not just the winner's, as `Sourced:` in Step 7.
Everything is keyed to the **primary worktree** (`git worktree list --porcelain`, first
entry), not the current one — a fresh worktree has none of this:
1. **Repo** — root `CLAUDE.md`, `docs/`; the ticket-key prefix most common in `git branch -r`
   (`origin/feat/<KEY>-*`; spec dir names next; `git log` subjects last — they also carry `REQ-`/`SDD-`
   ids) for `project_key`; an `https://<x>.atlassian.net` URL in docs, log or PR text for `base_url`.
2. **Earlier configs** — the primary worktree's own `.shipkit/config.yml` (a fresh worktree lacks it)
   and its `.shipkit/config.yml.bak-*`, then sibling projects' `.shipkit/config.yml` next to it.
   Reuse `jira`, and each submodule's `stack` and `branch` from there (not `staging_only`).
3. **Auto-memory** — `~/.claude/projects/<primary path, `/` and `.` → `-`>/memory/` (read `MEMORY.md`,
   then the files it points to).
4. **claude-mem** — `mem_search` with `project` = the primary worktree's directory name; skip silently
   if the tool isn't available. (Data lives in `~/.claude-mem/`; use the tool, don't open the DB.)

## Step 4 — Render `.shipkit/config.yml`

Render the full file. For a re-run (`SHIPKIT_CONFIG_EXISTS=1`), also compute a unified diff vs the
existing contents. **Always set `topology_mode`** from the probe — every skill branches on it.

**Multi-repo** (`TOPOLOGY_MODE=meta-with-submodules`):
```yaml
# .shipkit/config.yml — generated by shipkit bootstrap
topology_mode: meta-with-submodules
project: <repo-name>
remote: { host: <REMOTE_HOST>, workspace: <REMOTE_WORKSPACE> }
# optional knobs — uncomment to set; every skill that reads one has a default
# language: <e.g. vi>                         # questions and drafts to the user (default: what earlier sessions' memory says, else the language they write in)
# timezone: <IANA zone, e.g. Asia/Ho_Chi_Minh> # /developer's daily briefing and observer hours (default: the machine's)
# observer_hours: "<HH:MM-HH:MM>"              # when /developer's Slack observer runs and desktop notices show; off = no hours (leave it out for the default)
# verify: { allow_local_restart: true, allow_staging_key_local: true, max_model_calls: 40 }  # /verify's standing approvals for the ticket's local slot stack (default: ask) and an optional model-call budget
# git_ssh_rewrite: { from: "git@bitbucket.org:", to: "git@<host-alias>:" }  # .gitmodules URLs that need another SSH key
jira:
  base_url: <from sources>   # e.g. https://ooolab.atlassian.net
  project_key: <from sources> # e.g. AR
  # optional — /merge moves the ticket here once every PR is merged (looked up by transition NAME):
  # after_merge_transition: "TESTING"
  # qc_account_id: "<Jira accountId>"   # optional QC override — /merge otherwise derives it from your recent tickets
spec: { dir: <SPEC_DIR>, next_number: "<NEXT_SPEC>", zero_pad: <ZERO_PAD> }
branching:
  parent_prefix: "feat/{ticket}-{slug}"
  pr_target: staging         # child PRs validate on staging before main
  submodules:
    - { name: <name>, path: <path>, branch: <branch>, stack: <stack>, suffix: <suffix>, staging_only: <bool> }
    # …one line per detected submodule
scope_detection:
  <name>: [ <signals from Step 2> ]
```

**Single-repo** (`TOPOLOGY_MODE=single-repo` — no `.gitmodules`): no submodules, no fan-out, no
parent/child PRs, no bump. One feature branch, one PR.
```yaml
# .shipkit/config.yml — generated by shipkit bootstrap
topology_mode: single-repo
project: <repo-name>
remote: { host: <REMOTE_HOST>, workspace: <REMOTE_WORKSPACE> }
# optional knobs — uncomment to set; every skill that reads one has a default
# language: <e.g. vi>                         # questions and drafts to the user (default: what earlier sessions' memory says, else the language they write in)
# timezone: <IANA zone, e.g. Asia/Ho_Chi_Minh> # /developer's daily briefing and observer hours (default: the machine's)
# observer_hours: "<HH:MM-HH:MM>"              # when /developer's Slack observer runs and desktop notices show; off = no hours (leave it out for the default)
# verify: { allow_local_restart: true, allow_staging_key_local: true, max_model_calls: 40 }  # /verify's standing approvals for the ticket's local slot stack (default: ask) and an optional model-call budget
# git_ssh_rewrite: { from: "git@bitbucket.org:", to: "git@<host-alias>:" }  # .gitmodules URLs that need another SSH key
jira:
  base_url: <from sources>
  project_key: <from sources>
  # after_merge_transition: "TESTING"              # optional, used by /merge
  # qc_account_id: "<Jira accountId>"   # optional QC override — /merge otherwise derives it from your recent tickets
spec: { dir: <SPEC_DIR>, next_number: "<NEXT_SPEC>", zero_pad: <ZERO_PAD> }
branching:
  feature_prefix: "feat/{ticket}-{slug}"
  branch: <ROOT default branch, e.g. main>   # base the feature branch is cut from
  feature_base: <branch features PR into, e.g. main or dev>
  pr_target: <branch the single PR targets, e.g. main or dev>
target:
  stack: <ROOT_STACK>
scope_detection:
  <project>: [ <signals for ROOT_STACK from Step 2> ]
```

## Step 5 — Audit / dry-run early exit

If `$ARGUMENTS` contains `audit` or `--dry-run`: show the rendered file (or diff) and stop after Step 4.
Report "Audit complete — no files written. Run `/bootstrap` to write." 

## Step 6 — Write

If a config already exists, first back it up to `.shipkit/config.yml.bak-<ISO-timestamp>`, then write.
Create `.shipkit/` if absent. No confirmation.

After writing, verify with `test -f .shipkit/config.yml`; if missing, report the failure and stop.

Then turn on shipkit's output style for this project (not on audit / dry-run, which stopped at Step 5):

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/set-output-style.py" shipkit:shipkit --keep-existing
```

A plugin's style is named `<plugin>:<style>`, so the value is `shipkit:shipkit`; plain `shipkit` matches no style. It prints one line
(`set to 'shipkit:shipkit'`, `already 'shipkit:shipkit'`, or `kept as '<style>'` when the user had chosen another) —
Step 7 quotes that line. Exit 1 (the settings file is not valid JSON) is reported as a blocker for that file only; the config is
already written. Never pass `--scope user` or `--scope project` here: those change other people's sessions.

Then, **only when the ecc plugin is installed** (`grep -q '"ecc@' ~/.claude/plugins/installed_plugins.json`) and not on audit / dry-run: ecc's
context monitor prints `COST CRITICAL … Stop and inform the user about high cost before continuing` once a session passes $50. **This step asks nothing and
writes nothing** — `/bootstrap` runs in every fresh worktree, often unattended, and the settings file covers every session of the repository, so a question here
blocked coordinators nobody was watching. `REQUIRED: Read ${CLAUDE_PLUGIN_ROOT}/references/cost-notice.md` — the notice is information, `/run-pipeline auto` keeps going. Only read the
current value, for Step 7: `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/set-output-style.py" --show --env ECC_CONTEXT_MONITOR_COST_WARNINGS`; any file already holding a value → quote
the line of the file that holds it (`local:` first); none → Step 7 prints the tip (how to turn it off, how to undo it) and nothing is changed.

## Step 7 — Report
Print the written file (or the diff on a re-run), then:
```
✅ shipkit ready for <project>.
   Config:     .shipkit/config.yml  (<N> submodules: <names>)
   Spec dir:   <SPEC_DIR>  (next: <NEXT_SPEC>)
   Jira:       <project_key> @ <base_url>
   Sourced:    <value = winner (repo n, config n, memory n, claude-mem n), for project_key, base_url and
               any stack not probed — a source with no hit shows 0>
   Backed up:  <bak file or "none">
   Style:      <the line set-output-style.py printed, path shortened to .claude/settings.local.json>
   Cost warn:  <the line `--show` printed for ECC_CONTEXT_MONITOR_COST_WARNINGS, path shortened, when a file holds a value; else once:
               "ecc prints COST CRITICAL past $50; shipkit keeps going. To turn it off for this repo: python3 -I ${CLAUDE_PLUGIN_ROOT}/scripts/set-output-style.py --env
               ECC_CONTEXT_MONITOR_COST_WARNINGS=off --keep-existing (undo: --env ECC_CONTEXT_MONITOR_COST_WARNINGS --clear)"; the whole `Cost warn:` line is left out when ecc is not installed>

   Tip: commit .shipkit/config.yml so the whole team shares one config.
   Next: /run-pipeline <TICKET>
```
