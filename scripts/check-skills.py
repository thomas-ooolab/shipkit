#!/usr/bin/env python3
"""Lint every skills/*/SKILL.md frontmatter against the skill-authoring guidance.

Usage: python3 -I scripts/check-skills.py [--self-test]      exit 0 ok · 1 findings
Checks: `name` equals the directory; `description` is present, starts with "Use when", is <= 1024 characters, and gives
a Trigger line only when the skill takes arguments; a skill whose Trigger shows arguments has an `argument-hint`.
Also checks that every `${CLAUDE_PLUGIN_ROOT}/…` file a SKILL.md or reference points at exists.
A skill whose files call post-slack.js or jira-comment.py must point at references/write-through-scripts.md.
A DM draft is never shown before the DM history was read: the gate files (developer SKILL.md, humanize-text.md) name scripts/slack-dm-history.js before the draft/post step, and any file with a DM-drafting step points at it or at humanize-text.md.
A Slack draft names people as <@U…> mentions: the files that draft or post (developer SKILL.md, pr/review-loop.md, humanize-text.md, write-through-scripts.md) point at references/slack-mentions.md.
run-pipeline files never group a Slack post with Jira under an approval gate while pr/review-loop.md posts Slack without one (AR-685).
No skill or reference names `--wait-submit` or `--for tui-idle` (the Ready+send loop is scripts/send-when-ready.sh, never hand-written).
No skill, reference or agent text names a kiro route (kiro-cli, --trust-all-tools, --agent kiro, a warm terminal): claude workers only.
bootstrap, run-pipeline and assign never ask (AskUserQuestion) about settings or ecc cost warnings and point at references/cost-notice.md.
A skill that has an agent drive a browser must point at references/browser-agents.md and scripts/cleanup-browsers.sh.
The skills in SCOPED (pr, assign, bugfix) must point at references/scoped-tests.md.
The files in BORROWED must keep the "borrowed capability not found" warning to the dev (a capability owned by another ticket is verified, not assumed).
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_DESC = 1024

def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        v = v.strip()
        fm[k.strip()] = json.loads(v) if v.startswith('"') else v
    return fm

def lint(skill_dir, text):
    out = []
    fm = frontmatter(text)
    if fm is None:
        return ["no frontmatter"]
    if fm.get("name") != skill_dir:
        out.append(f"name {fm.get('name')!r} != directory {skill_dir!r}")
    d = fm.get("description", "")
    if not d:
        out.append("no description")
    else:
        if not d.lower().startswith("use when"):
            out.append("description does not start with 'Use when'")
        if len(d) > MAX_DESC:
            out.append(f"description is {len(d)} chars (max {MAX_DESC})")
        trig = re.search(r"Trigger: /[\w:-]+ (\S.*?)(\.|$)", d)
        if trig and "argument-hint" not in fm:
            out.append("Trigger shows arguments but there is no argument-hint")
    return out

def missing_refs(text):
    return [p for p in sorted(set(re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+\.(?:json|js|md|sh|py|txt|swift))", text)))
            if not (ROOT / p).exists()]

def writes_lint(texts):
    """A skill whose files call a Slack/Jira write script must point at the shared rule for writing through scripts."""
    if re.search(r"jira-comment\.py|post-slack\.js", texts) and "write-through-scripts.md" not in texts:
        return ["calls post-slack.js / jira-comment.py but never points at references/write-through-scripts.md"]
    return []

BORROWED = ["references/open-question-options.md", "references/jira-comment-rules.md", "skills/cross-check/SKILL.md",
            "skills/plan-deep/SKILL.md", "skills/spec-from-ticket/SKILL.md", "skills/clarify/SKILL.md"]

def borrowed_lint(texts):
    """Each file in BORROWED must still tell the dev "borrowed capability not found" before relying on another ticket's capability; texts maps path -> text."""
    return [f"{p} lost the 'borrowed capability not found' warning" for p in BORROWED
            if "borrowed capability not found" not in " ".join(texts.get(p, "").lower().replace("*", "").split())]

PREMISE = {"references/open-question-options.md": ("values (dev-only)", "settled at plan time", "re-read whenever a new fact", "restriction-claims.md"),
           "skills/spec-from-ticket/SKILL.md": ("Premise check", "values:", "restriction-claims.md"),
           "skills/clarify/SKILL.md": ("Premise check", "values:", "restriction-claims.md"),
           "skills/cross-check/SKILL.md": ("restriction-claims.md", "premise-risk", "incoherent-restriction"),
           "skills/cross-check/restriction-claims.md": ("Access matrix", "Noun check", "Two exits", "incoherent-restriction"),
           "skills/plan-deep/SKILL.md": ("restriction-claims.md", "role × route")}

def premise_lint(texts):
    """A question for the PO that splits on a type, kind, status, role or plan is written after the real values were listed (a `values:` line), a deferral such as 'settled at plan time' is a lookup, and a line already decided is re-read on new facts; texts maps path -> text."""
    return [f"{p} lost '{w}'" for p, ws in PREMISE.items() for w in ws if w not in texts.get(p, "")]

SCOPED = ["skills/pr/SKILL.md", "skills/assign/SKILL.md", "skills/bugfix/SKILL.md"]

def scoped_lint(texts):
    """The skills that run tests must point at the shared scoped-tests rule, not run the whole suite on their own."""
    return [f"{p} runs tests but never points at references/scoped-tests.md" for p in SCOPED if "scoped-tests.md" not in texts.get(p, "")]

def handwritten_send_lint(text):
    """A skill never tells a session to write its own "wait until the agent is ready, then send" loop: `--wait-submit` and `--for tui-idle` are the
    building blocks of that loop and live only in scripts/send-when-ready.sh (a hand-written one matched `^agent` against `SCREEN=agent`, never sent, exited 0)."""
    return [f"names '{w}': a skill calls scripts/send-when-ready.sh, it never hand-writes the Ready+send loop" for w in ("--wait-submit", "tui-idle") if w in text]

NO_SETTINGS_QUESTION = ("bootstrap", "run-pipeline", "assign")
SETTINGS_WORDS = re.compile(r"settings\.local\.json|settings\.json|set-output-style\.py|ECC_CONTEXT_MONITOR|cost.warn", re.I)

def settings_question_lint(name, texts):
    """/bootstrap, /run-pipeline and /assign never ask the user about settings (an ecc cost warning, a settings file): they run in fresh worktrees and in `auto`, where
    nobody answers and a coordinator blocked on the question (AR-683, AR-674). A `##` section of their files that names both AskUserQuestion and a settings word fails; each must also
    point at references/cost-notice.md (ecc's COST CRITICAL line is information, never a stop)."""
    out = []
    for section in re.split(r"(?m)^## ", texts):
        if "AskUserQuestion" in section and SETTINGS_WORDS.search(section):
            out.append(f"a section asks (AskUserQuestion) about settings / ecc cost warnings: '{section.splitlines()[0][:60]}' — decide unattended, never ask")
    if "references/cost-notice.md" not in texts:
        out.append("does not point at references/cost-notice.md")
    return out

DM_GATE = ("skills/developer/SKILL.md", "references/humanize-text.md")
DM_DRAFT = re.compile(r"(?:draft|compose|write|send|ping)\w*[^.\n|]{0,40}\bDMs?\b|\bDMs?\b[^.\n|]{0,40}\bdrafts?\b", re.I)

def dm_history_lint(rel, text):
    """A DM draft is never shown before the DM's history was read (AR session 2026-11-18: the lookup tool was declined, the DM was drafted with the pronouns left out, the history never read).
    The gate files must name scripts/slack-dm-history.js and say a draft is "never shown" without it, with the history read BEFORE the draft step; any other skill or reference that
    has a DM-drafting step must point at the script (or at humanize-text.md, which carries step 0)."""
    out = []
    if rel in DM_GATE:
        if "slack-dm-history.js" not in text or "never shown" not in text:
            out.append("must say a DM draft is never shown unless scripts/slack-dm-history.js (or an equivalent read) returned history in the same turn")
        elif rel == "references/humanize-text.md" and text.index("slack-dm-history.js") > text.index("1. **Draft**"):
            out.append("the DM history read (step 0, slack-dm-history.js) must come before the Draft step")
        elif rel == "skills/developer/SKILL.md":
            hard = text[text.index("## Hard rule: post directly"):]
            if "slack-dm-history.js" not in hard or ("post-slack.js" in hard and hard.index("slack-dm-history.js") > hard.index("post-slack.js")):
                out.append("*Hard rule: post directly* must name slack-dm-history.js before it names post-slack.js")
    elif DM_DRAFT.search(text) and "slack-dm-history.js" not in text and "humanize-text.md" not in text:
        out.append("has a DM-drafting step but no history-read step (scripts/slack-dm-history.js, references/humanize-text.md step 0) before it")
    return out

MENTION_GATE = ("skills/developer/SKILL.md", "skills/pr/review-loop.md", "references/humanize-text.md", "references/write-through-scripts.md")

def mention_lint(rel, text):
    """A person named in a Slack post is a real <@U…> mention (2026-11-18: "báo chi.ttk retest" went out as plain text, nobody tagged): the files that draft or post to Slack
    in the user's name must point at references/slack-mentions.md, which must keep the resolve command and the post-slack.js backstop."""
    if rel in MENTION_GATE:
        return [] if "slack-mentions.md" in text else ["a Slack draft names people: must point at references/slack-mentions.md (every named person is <@U…>, resolved before the draft is shown)"]
    if rel == "references/slack-mentions.md":
        return [f"must keep '{w}'" for w in ("slack-dm-history.js", "--resolve", "MENTION_ERROR", "before the draft is") if w not in text]
    return []

BROWSER_SKILLS = {"verify", "design-recon", "assign", "bugfix", "run-pipeline"}

def transport_lint(text):
    """/assign's SKILL.md must keep the transport gate: print + record the `transport:` line first, and no Agent tool in an Orca worktree."""
    need = ("Step 1.5 — Transport gate", "transport: orca (worktree", "transport: agent (reason", "Orca worktree present = Orca workers, always", "forbidden for dispatch")
    return [f"skills/assign/SKILL.md lost the transport gate text '{w}'" for w in need if w not in text]

def reuse_lint(orca_mode, skill):
    """/assign never calls worker-start --terminal on a settled worker (Orca refuses it: agent_unconfigured); the follow-up brief carries the old handle and the commits left."""
    out = [f"skills/assign/orca-mode.md lost '{w}'" for w in ("A settled terminal is never reused", "previous=<old handle>", "asks to \"reuse\" a worker", "`Idle close:` line") if w not in orca_mode]
    out += [f"skills/assign/{n} still says '{w}'" for n, t in (("orca-mode.md", orca_mode), ("SKILL.md", skill)) for w in ("Reuse before create", "Reuse is tried", "reuse refused", "Kiro terminals only") if w in t]
    return out + ([] if "A settled terminal is never reused" in skill else ["skills/assign/SKILL.md lost 'A settled terminal is never reused' in the gotcha"])

KIRO_FORBIDDEN = ("kiro-cli", "--trust-all-tools", "--agent kiro", "kiro|claude", "claude|kiro", "kiro-route-guard", "kiro-trust-all", "kiro-allow-once", "warm terminal", "Kiro first")

def kiro_free_lint(texts):
    """shipkit starts claude workers only (kiro was dropped 2026-12-02): no skill, reference or agent text names a kiro route again. `texts` maps path -> text."""
    return [f"{p} mentions '{w}': shipkit starts claude workers only" for p, tx in sorted(texts.items()) for w in KIRO_FORBIDDEN if w in tx]

REVIEW_LOOP_RULES = ("Severity stop", "one** `/assign` pass", "sweep the PR's diff", "goes in the PR description", "ignores everything else in the message",
                     "shipkit:decisions:start", "shipkit:focus:start", "Answered ledger first", "UNVERIFIABLE", "full review <links>", "only at a decision point",
                     "not a stall", "--per-pr", "per_pr_file_threshold", "never two in a row", "Full-review gate", "max_unreviewed_code_lines", "Nothing changed → no post")

def review_loop_lint(loop, config):
    """/pr's review loop keeps its rules for the bot (no memory, slow, nit-by-nit, reads only the PR description): severity stop, one batched fix pass with a sweep, answered items in the PR description (Decisions made block) and a signature ledger, the trigger is the bare command, status line is not a verdict, quiet reporting, a wait longer than a real review, per-PR mode. `loop` is review-loop.md + decisions-block.md + per-pr-review.md + SKILL.md."""
    out = [f"skills/pr/review-loop.md lost '{r}'" for r in REVIEW_LOOP_RULES if r not in loop]
    if config.get("waiter", {}).get("default_timeout_minutes", 0) < 20:
        out.append("skills/pr/config.json waiter.default_timeout_minutes is below 20 (a full review takes 12-15 minutes)")
    return out

SLACK_GATE = re.compile(r"(?:Jira/Slack|Slack/Jira|Jira (?:or|and) Slack|Slack (?:or|and) Jira)[^.\n]{0,80}(?:approv|waits? for the user)"
                        r"|approv[^.\n]{0,40}(?:Jira/Slack|Jira (?:or|and) Slack)|every Jira and Slack post|any Jira/Slack post", re.I)

def slack_gate_lint(review_loop, pipeline_texts):
    """Two rule sets must not disagree: /pr's review loop posts Slack with no approval wait (Jira only waits), so no run-pipeline file may group a Slack
    post with Jira under an approval gate, and loop-rules.md must say a Slack post never waits (AR-685). `pipeline_texts` maps path -> text."""
    if "no approval wait" not in review_loop:
        return ["skills/pr/review-loop.md lost 'no approval wait' for Slack: update this check and run-pipeline/loop-rules.md together"]
    out = [f"{p} groups a Slack post with Jira under an approval gate ('{m.group(0)}'), review-loop.md posts Slack with no approval wait"
           for p, t in pipeline_texts.items() for m in SLACK_GATE.finditer(t)]
    if "A Slack post never waits for approval" not in pipeline_texts.get("skills/run-pipeline/loop-rules.md", ""):
        out.append("skills/run-pipeline/loop-rules.md lost 'A Slack post never waits for approval'")
    return out

REPORT_STYLE_MARK = "<!-- report-style:v2 -->"

def report_style_lint(text):
    """Every SKILL.md opens with the Report style block (written in the file, not pointed at); the fixed marker line must sit in its first 25 lines."""
    return [] if REPORT_STYLE_MARK in "\n".join(text.splitlines()[:25]) else [f"no '{REPORT_STYLE_MARK}' Report style block at the top of SKILL.md"]

def output_style_lint(text):
    """A shipped output style keeps Claude Code's coding instructions and never forces itself on: README promises that installing the plugin changes nothing, and force-for-plugin would override every user's outputStyle."""
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    head = m.group(1) if m else ""
    out = [f"output style has no '{k}:' in its frontmatter" for k in ("name", "description") if not re.search(rf"^{k}:", head, re.M)]
    if not re.search(r"^keep-coding-instructions:\s*true\s*$", head, re.M):
        out.append("output style lost 'keep-coding-instructions: true'")
    if re.search(r"^force-for-plugin:\s*true", head, re.M):
        out.append("output style sets force-for-plugin: true, which overrides the user's outputStyle in every session")
    return out

def browser_lint(name, texts):
    """A skill that has an agent drive a browser must point at the rules and at the cleanup script (stopping an agent does not stop its browsers)."""
    if (name in BROWSER_SKILLS or re.search(r"playwright|browser_navigate|chrome-headless", texts, re.I)) and not all(
            w in texts for w in ("references/browser-agents.md", "scripts/cleanup-browsers.sh")):
        return ["drives a browser but does not point at references/browser-agents.md and scripts/cleanup-browsers.sh"]
    return []

def hidden_lint(hidden, texts):
    """A skill with `user-invocable: false` refuses a typed `/name`: no file sends it with send-when-ready.sh, and run-pipeline keeps the rule that stages go through the Skill tool."""
    out = [f"{p} types /{h} with send-when-ready.sh, but {h} is user-invocable: false (a typed slash is refused)"
           for p, t in sorted(texts.items()) for h in sorted(hidden) if re.search(r'send-when-ready\.sh[^\n]*"/' + re.escape(h) + r'\b', t)]
    rp = texts.get("skills/run-pipeline/SKILL.md", "")
    if hidden and not ("user-invocable: false" in rp and "Skill tool" in rp):
        out.append("skills/run-pipeline/SKILL.md lost the rule that user-invocable: false stages are dispatched with the Skill tool")
    return out

def self_test():
    good = '---\nname: x\ndescription: "Use when a thing. Trigger: /x <t>"\nargument-hint: "<t>"\n---\nbody\n'
    assert lint("x", good) == []
    assert lint("y", good) == ["name 'x' != directory 'y'"]
    assert "description does not start with 'Use when'" in lint("x", good.replace("Use when", "Does"))
    assert any("argument-hint" in f for f in lint("x", good.replace('argument-hint: "<t>"\n', "")))
    assert any("chars" in f for f in lint("x", good.replace("a thing", "a" * 1100)))
    assert missing_refs("see ${CLAUDE_PLUGIN_ROOT}/scripts/nope-xyz.sh and ${CLAUDE_PLUGIN_ROOT}/scripts/probe.sh") == ["scripts/nope-xyz.sh"]
    assert writes_lint("run post-slack.js") != [] and writes_lint("jira-comment.py post") != []
    assert writes_lint("run post-slack.js; see references/write-through-scripts.md") == [] and writes_lint("no writes here") == []
    assert borrowed_lint({p: "⚠ borrowed capability\nnot found: X" for p in BORROWED}) == [] and len(borrowed_lint({})) == len(BORROWED)
    assert scoped_lint({p: "see references/scoped-tests.md" for p in SCOPED}) == [] and len(scoped_lint({})) == len(SCOPED)
    assert premise_lint({p: " ".join(ws) for p, ws in PREMISE.items()}) == [] and len(premise_lint({})) == sum(map(len, PREMISE.values()))
    assert handwritten_send_lint("run terminal send --text x --enter --wait-submit 10") != [] and handwritten_send_lint("terminal wait --for tui-idle") != []
    assert handwritten_send_lint("bash send-when-ready.sh <handle> \"<text>\"") == [] and handwritten_send_lint("terminal send --text \"\" --enter") == []
    cn = "references/cost-notice.md"
    assert settings_question_lint("bootstrap", "## Step 6\nwrites " + cn) == [] and settings_question_lint("assign", "## Gotchas\nAskUserQuestion what to implement " + cn) == []
    assert len(settings_question_lint("bootstrap", "## Step 6\nAskUserQuestion: Turn off ecc's cost warnings? set-output-style.py " + cn)) == 1
    assert len(settings_question_lint("run-pipeline", "## Step 6\nAskUserQuestion about settings.local.json")) == 2 and settings_question_lint("bootstrap", "no pointer") != []
    both = "references/browser-agents.md scripts/cleanup-browsers.sh"
    gate = "Step 1.5 — Transport gate transport: orca (worktree transport: agent (reason Orca worktree present = Orca workers, always forbidden for dispatch"
    assert transport_lint(gate) == [] and len(transport_lint("")) == 5 and transport_lint(gate.replace("forbidden for dispatch", "")) != []
    ok_o, ok_s = "A settled terminal is never reused. previous=<old handle>. asks to \"reuse\" a worker. `Idle close:` line", "A settled terminal is never reused"
    assert reuse_lint(ok_o, ok_s) == [] and len(reuse_lint("", "")) == 5 and reuse_lint(ok_o + " Reuse before create", ok_s) != [] and reuse_lint(ok_o, "") != []
    assert kiro_free_lint({"a.md": "claude workers only; kiro is no longer started"}) == [] and len(kiro_free_lint({"a.md": "run kiro-cli chat --trust-all-tools"})) == 2
    assert kiro_free_lint({"a.md": "[--agent claude|kiro]"}) != [] and kiro_free_lint({"a.md": "open a warm terminal"}) != []
    assert review_loop_lint(" ".join(REVIEW_LOOP_RULES), {"waiter": {"default_timeout_minutes": 20}}) == []
    assert len(review_loop_lint("", {})) == len(REVIEW_LOOP_RULES) + 1 and review_loop_lint(" ".join(REVIEW_LOOP_RULES), {"waiter": {"default_timeout_minutes": 10}}) != []
    rl, lr = "Slack: post it — no approval wait.", "skills/run-pipeline/loop-rules.md"
    ok = {lr: "A Slack post never waits for approval. Jira comment waits for approval."}
    assert slack_gate_lint(rl, ok) == [] and slack_gate_lint("", ok) != [] and slack_gate_lint(rl, {lr: "x"}) != []
    for bad_text in ("a Jira/Slack draft that waits for the user's approval", "every Jira and Slack post stays the user's", "never posts to Jira or Slack without the user's approval", "Never auto: any Jira/Slack post"):
        assert slack_gate_lint(rl, {lr: ok[lr], "skills/run-pipeline/SKILL.md": bad_text}) != [], bad_text
    assert slack_gate_lint(rl, {lr: ok[lr], "skills/run-pipeline/SKILL.md": "never posts a Jira comment the user has not approved; Slack posts of /pr go out"}) == []
    assert report_style_lint("---\n---\n# t\n\n" + REPORT_STYLE_MARK + "\n> x") == [] and report_style_lint("# t\nbody") != []
    assert report_style_lint("\n" * 40 + REPORT_STYLE_MARK) != []
    assert browser_lint("verify", "") != [] and browser_lint("x", "uses Playwright") != [] and browser_lint("x", "uses Playwright " + both) == []
    assert browser_lint("x", "no browsers here") == [] and browser_lint("assign", both) == [] and browser_lint("assign", "references/browser-agents.md") != []
    st = "---\nname: s\ndescription: d\nkeep-coding-instructions: true\n---\nbody\n"
    assert output_style_lint(st) == [] and output_style_lint("body only") != []
    assert output_style_lint(st.replace("keep-coding-instructions: true", "keep-coding-instructions: false")) != []
    assert any("force-for-plugin" in f for f in output_style_lint(st.replace("---\nbody", "force-for-plugin: true\n---\nbody")))
    assert any("'description:'" in f for f in output_style_lint(st.replace("description: d\n", "")))
    good = "## Hard rule: post directly\nA DM draft is never shown unless slack-dm-history.js printed HISTORY.\nnode post-slack.js"
    assert dm_history_lint("skills/developer/SKILL.md", good) == []
    assert dm_history_lint("skills/developer/SKILL.md", good.replace("slack-dm-history.js", "x")) != []                       # the gate lost its script
    assert dm_history_lint("skills/developer/SKILL.md", "## Hard rule: post directly\npost-slack.js then slack-dm-history.js never shown") != []   # history read after the post
    hz = "0. history: slack-dm-history.js; a DM draft is never shown without it\n1. **Draft** the text"
    assert dm_history_lint("references/humanize-text.md", hz) == [] and dm_history_lint("references/humanize-text.md", hz.replace("never shown", "ok")) != []
    assert dm_history_lint("references/humanize-text.md", "1. **Draft** x\n0. slack-dm-history.js never shown") != []              # read after the draft step
    assert dm_history_lint("skills/x/SKILL.md", "Draft the DM and show it") != [] and dm_history_lint("skills/x/SKILL.md", "Draft the DM; see humanize-text.md") == []
    assert dm_history_lint("skills/x/SKILL.md", "Post a thread reply, never a DM history") == []
    assert mention_lint("skills/developer/SKILL.md", "see references/slack-mentions.md") == [] and mention_lint("skills/pr/review-loop.md", "tag the reviewer") != []
    assert mention_lint("references/slack-mentions.md", "slack-dm-history.js --resolve MENTION_ERROR before the draft is shown") == [] and len(mention_lint("references/slack-mentions.md", "--resolve")) == 3
    assert mention_lint("skills/x/SKILL.md", "anything") == []
    rp = {"skills/run-pipeline/SKILL.md": "dispatch with the Skill tool: user-invocable: false"}
    assert hidden_lint({"plan-deep"}, rp) == [] and hidden_lint(set(), {}) == [] and hidden_lint({"plan-deep"}, {}) != []
    assert hidden_lint({"plan-deep"}, {**rp, "a.md": 'bash send-when-ready.sh <h> "/plan-deep T-1" 240'}) != []
    assert hidden_lint({"plan-deep"}, {**rp, "a.md": 'bash send-when-ready.sh <h> "/run-pipeline T-1 auto" 240'}) == []
    print("check-skills: self-test ok")

def main():
    if "--self-test" in sys.argv:
        return self_test()
    bad = 0
    files = sorted(set((ROOT / "skills").glob("*/*.md")) | set((ROOT / "references").glob("*.md")))
    for f in files:
        text = f.read_text()
        out = lint(f.parent.name, text) if f.name == "SKILL.md" else []
        if f.name == "SKILL.md":
            dir_texts = "\n".join(p.read_text() for p in sorted(f.parent.glob("*.md")))
            out += writes_lint(dir_texts) + browser_lint(f.parent.name, dir_texts) + report_style_lint(text)
            if f.parent.name in NO_SETTINGS_QUESTION:
                out += settings_question_lint(f.parent.name, dir_texts)
        rel = f.relative_to(ROOT)
        out += [f"points at missing file ${{CLAUDE_PLUGIN_ROOT}}/{p}" for p in missing_refs(text)] + handwritten_send_lint(text) + dm_history_lint(str(rel), text) + mention_lint(str(rel), text)
        if out:
            bad += 1
            print(f"FAIL {rel}")
            for o in out:
                print(f"       {o}")
    texts = {p: (ROOT / p).read_text() for p in BORROWED + SCOPED + list(PREMISE) if (ROOT / p).exists()}
    lost = borrowed_lint(texts) + scoped_lint(texts) + premise_lint(texts) + transport_lint(texts.get("skills/assign/SKILL.md", ""))
    lost += review_loop_lint("\n".join((ROOT / "skills/pr" / n).read_text() for n in ("review-loop.md", "decisions-block.md", "per-pr-review.md", "SKILL.md")), json.loads((ROOT / "skills/pr/config.json").read_text()))
    lost += reuse_lint((ROOT / "skills/assign/orca-mode.md").read_text(), texts.get("skills/assign/SKILL.md", ""))
    lost += kiro_free_lint({str(q.relative_to(ROOT)): q.read_text() for g in ("skills/*/*.md", "references/*.md", "agents/*.md") for q in sorted(ROOT.glob(g))})
    lost += slack_gate_lint((ROOT / "skills/pr/review-loop.md").read_text(), {str(p.relative_to(ROOT)): p.read_text() for p in sorted((ROOT / "skills/run-pipeline").glob("*.md"))})
    hidden = {f.parent.name for f in files if f.name == "SKILL.md" and (frontmatter(f.read_text()) or {}).get("user-invocable") == "false"}
    lost += hidden_lint(hidden, {str(f.relative_to(ROOT)): f.read_text() for f in files})
    for f in sorted((ROOT / "output-styles").glob("*.md")):
        lost += [f"{f.relative_to(ROOT)}: {o}" for o in output_style_lint(f.read_text())]
    for o in lost:
        bad += 1
        print(f"FAIL {o}")
    print(f"{'ok  ' if not bad else 'FAIL'} check-skills: {len(files)} files, {bad} with findings")
    sys.exit(1 if bad else 0)

main()
