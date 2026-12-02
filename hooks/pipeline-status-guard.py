#!/usr/bin/env python3
"""PreToolUse hook: a `Status:` or `Next:` line written to `.shipkit/pipeline-<KEY>.md` never carries a cost figure or a cost word (AR-581).

A coordinator that lost references/cost-notice.md in a /compact wrote `Status: waiting-user · verify not started: session cost 175 USD, user decides` and stopped before /verify.
The rule ("cost is never a stop, never in a report") lives in skills and survives only while someone reads it; this hook holds in every session, loaded or not.

Blocked: a Write / Edit / MultiEdit of a `.shipkit/pipeline-*.md` file that ADDS a line starting `Status:` or `Next:` (optionally after `- `) which matches
USD, a dollar amount, `cost`, `expensive` or `tốn`. A line already in the file is left alone, so an old line never blocks an unrelated edit.
stdin: the hook JSON (tool_name, tool_input). Exit 0 = allow; exit 2 = block, the reason on stderr goes to the model.

Second rule (AR-679): the same call may not ADD a `passed @` detail line to the `review` stage unless that stage block also holds an `advisory pass:` line or
`advisory: none qualifies` (skills/run-pipeline/loop-rules.md §4, §12). A coordinator wrote `passed @` for a review that had seven qualifying advisories and no advisory pass.
A `passed @` line already in the file is left alone.

Third rule (AR-679 R5): a Write / Edit / MultiEdit of `.shipkit/follow-ups-*.md` may not ADD an entry with `kind: PO`, `kind: policy` or `kind: contract` unless the entry
(a block that starts at a heading or a column-0 `- ` line that is not a field such as `- kind:`) also holds `decider:` and `decision needed:` lines (loop-rules.md §2 (c), §12). A coordinator listed a limit mismatch
as "PO/contract" with no decision and no decider; the code and the user's earlier decision already answered it. An entry already in the file is left alone.
Usage: python3 -I pipeline-status-guard.py [--self-test]
"""
import json, os, re, sys, tempfile

TARGET = re.compile(r"(?:^|/)\.shipkit/pipeline-[^/]+\.md$")
LINE = re.compile(r"^\s*(?:[-*]\s*)?(?:Status|Next):", re.I)
STAGE = re.compile(r"^\s*-\s*\[[ xX]\]\s*(?:\d+(?:\.\d+)?\s+)?review\b(?!-)", re.I)
ANY_STAGE = re.compile(r"^\s*-\s*\[[ xX]\]")
ADVISORY = re.compile(r"advisory pass:|advisory: none qualifies", re.I)
FOLLOWUPS = re.compile(r"(?:^|/)\.shipkit/follow-ups-[^/]+\.md$")
ENTRY = re.compile(r"^(?:#|[-*]\s(?!\s*(?:kind|visible|decision needed|decision|decider|why|file|status)\s*:))", re.I)
DECIDED = re.compile(r"kind:\s*(?:PO|policy|contract)\b", re.I)
COST = re.compile(r"USD|\$\s?\d|\bcosts?\b|expensive|tốn", re.I)
MSG = ("shipkit pipeline-status-guard: blocked — a `Status:` / `Next:` line of the pipeline state file carries a cost word or figure ({line!r}). "
       "Cost is never a stop and never in a report (references/cost-notice.md): delete the cost part, and if the run is stopping, write the real reason "
       "(a gate, a failed stage, a pending reply) or no stop at all and run the stage.")


def bad_lines(new_text, old_text=""):
    old = set(old_text.splitlines())
    return [l.strip() for l in new_text.splitlines() if l not in old and LINE.match(l) and COST.search(l)]


MSG2 = ("shipkit pipeline-status-guard: blocked — the `review` stage gets a `passed @` line ({line!r}) with no `advisory pass: <k>/6` line and no `advisory: none qualifies` line in the stage. "
        "A review PASS comes after its advisory passes (loop-rules.md §12): write `  - detail: advisory pass: <k>/6 · <n> to fix, <m> left to report` (or `advisory: none qualifies` when no advisory qualifies) first, run the passes, then write `passed @`.")


def review_pass_without_advisory(new_text, old_text=""):
    old = set(old_text.splitlines())
    block, found = None, []
    for l in new_text.splitlines() + [None]:
        if l is None or ANY_STAGE.match(l):
            if block is not None and not any(ADVISORY.search(b) for b in block):
                found += [b.strip() for b in block if "passed @" in b and b not in old]
            block = [] if l is not None and STAGE.match(l) else None
        elif block is not None:
            block.append(l)
    return found


MSG3 = ("shipkit pipeline-status-guard: blocked — a follow-up entry of kind PO / policy / contract has no `decision needed:` and `decider:` line ({line!r}). "
        "Name the decision and who decides it (loop-rules.md §2 (c)). If the code, the spec or an earlier decision of the user already answers it, or this PR's own change caused it, "
        "it is not an entry: fix it in the round (loop-rules.md §2 (a), (b)).")


def undecided_entries(new_text, old_text=""):
    old = set(old_text.splitlines())
    block, found = [], []

    def close():
        if any(DECIDED.search(b) and b not in old for b in block) and not (any("decider:" in b for b in block) and any("decision needed:" in b for b in block)):
            found.append(next(b.strip() for b in block if DECIDED.search(b)))
    for l in new_text.splitlines():
        if ENTRY.match(l) and block:
            close()
            block = []
        block.append(l)
    close()
    return found


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def resulting(tool, ti, old):
    """The file text after the call (Write: the content; Edit / MultiEdit: the replacements applied to what is there)."""
    if tool == "Write":
        return ti.get("content") or ""
    text = old
    for e in (ti.get("edits") if tool == "MultiEdit" else [ti]) or []:
        a, b = e.get("old_string") or "", e.get("new_string") or ""
        if not a:
            text += "\n" + b
        else:
            text = text.replace(a, b) if e.get("replace_all") else text.replace(a, b, 1)
    return text


def decide(event):
    tool, ti = event.get("tool_name"), event.get("tool_input") or {}
    path = ti.get("file_path") or ""
    p = path.replace("\\", "/")
    if tool not in ("Write", "Edit", "MultiEdit") or not (TARGET.search(p) or FOLLOWUPS.search(p)):
        return None
    old = read(path)
    new = resulting(tool, ti, old)
    if FOLLOWUPS.search(p):
        bad = undecided_entries(new, old)
        return MSG3.format(line=bad[0]) if bad else None
    bad = bad_lines(new, old)
    if bad:
        return MSG.format(line=bad[0])
    bad = review_pass_without_advisory(new, old)
    return MSG2.format(line=bad[0]) if bad else None


def self_test():
    ok = True
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, ".shipkit"))
        p = os.path.join(d, ".shipkit", "pipeline-AR-1.md")
        q = os.path.join(d, ".shipkit", "notes.md")
        with open(p, "w") as f:
            f.write("# Pipeline state — AR-1\nStatus: running · verify\nNext: run /verify\n")
        W = lambda path, c: {"tool_name": "Write", "tool_input": {"file_path": path, "content": c}}
        E = lambda path, a, b: {"tool_name": "Edit", "tool_input": {"file_path": path, "old_string": a, "new_string": b}}
        cases = [
            ("Write: a cost line in Status", W(p, "Status: waiting-user · verify not started: session cost 175 USD, user decides\n"), True),
            ("Write: USD in Next", W(p, "Status: running\nNext: skip verify, 175 USD spent\n"), True),
            ("Write: a dollar amount", W(p, "- Status: running · about $50 so far\n"), True),
            ("Write: tốn", W(p, "Status: waiting-user · quá tốn\n"), True),
            ("Write: expensive", W(p, "Status: waiting-user · the review is expensive\n"), True),
            ("Edit: the new text has cost, the old line had not", E(p, "Status: running · verify", "Status: running · verify, cost 3 USD"), True),
            ("Edit: only the part after the prefix carries cost", E(p, "running · verify", "waiting-user · cost 175 USD"), True),
            ("Write: a clean Status and Next", W(p, "Status: waiting-user · merge: pipeline red\nNext: wait for the pipeline\n"), False),
            ("Write: cost in a detail line, not Status or Next", W(p, "Status: running\n  - detail: costs table 3/3\n"), False),
            ("Write: Rules header that names cost", W(p, "Rules: cost never stops a stage; no cost figure in Status or Next\nStatus: running\n"), False),
            ("Write to another file", W(q, "Status: cost 175 USD\n"), False),
            ("Edit: an unrelated edit", E(p, "Next: run /verify", "Next: run /pr"), False),
            ("Write: review passed @ with no advisory line", W(p, "- [x] 3 review  — /review-changes\n  - detail: passed @ root=1a2b3c4 be=5d6e7f8\n- [ ] 4 prs\n"), True),
            ("Write: review passed @ in a standard-flow stage line", W(p, "- [x] 4 review        — /review-changes\n  - detail: 0 blocking, 7 advisory\n  - detail: passed @ root=1a2b3c4\n- [ ] 4.5 verify\n"), True),
            ("Write: review passed @ with an advisory pass line", W(p, "- [x] 3 review  — /review-changes\n  - detail: advisory pass: 2/6 · 0 to fix, 1 left to report\n  - detail: passed @ root=1a2b3c4\n"), False),
            ("Write: review passed @ with advisory: none qualifies", W(p, "- [x] 3 review  — /review-changes\n  - detail: advisory: none qualifies\n  - detail: passed @ root=1a2b3c4\n"), False),
            ("Write: verify passed @ needs no advisory line", W(p, "- [x] 4.5 verify  — /verify\n  - detail: passed @ root=1a2b3c4\n"), False),
            ("Write: a review stage with no passed @ line", W(p, "- [ ] 3 review  — /review-changes\n  - detail: round 1/3 · 2 blocking\n"), False),
            ("another tool", {"tool_name": "Bash", "tool_input": {"command": "echo cost"}}, False),
        ]
        for label, ev, want in cases:
            got = bool(decide(ev))
            print(("ok    " if got == want else "FAIL  ") + label)
            ok = ok and got == want
        fu = os.path.join(d, ".shipkit", "follow-ups-AR-1.md")
        for label, body, want in (
                ("follow-ups: kind PO with no decider", "- task_count cap\n  kind: PO\n  visible: docs\n  why: product question\n", True),
                ("follow-ups: kind contract, decider but no decision", "### cap\n- kind: contract\n- decider: PO\n", True),
                ("follow-ups: kind policy with decision and decider", "### retry rule\n- kind: policy\n- decision needed: fail, wait or retry a dependent\n- decider: PO (Lan)\n", False),
                ("follow-ups: kind PO one-line entry with both fields", "- cap — kind: PO · decision needed: 12 or 30 · decider: PO\n", False),
                ("follow-ups: kind text-fix needs no decider", "- stale comment\n  kind: text-fix\n", False),
                ("follow-ups: second entry undecided after a decided one", "- a\n  kind: PO\n  decision needed: x\n  decider: y\n- b\n  kind: policy\n", True)):
            got = bool(decide(W(fu, body)))
            print(("ok    " if got == want else "FAIL  ") + label)
            ok = ok and got == want
        with open(fu, "w") as f:
            f.write("- old\n  kind: PO\n")
        keep = decide(E(fu, "- old", "- old entry"))     # an entry already in the file does not block an unrelated edit
        print(("ok    " if not keep else "FAIL  ") + "follow-ups: an old undecided entry does not block an edit elsewhere")
        ok = ok and not keep
        with open(p, "w") as f:
            f.write("Status: waiting-user · old line, cost 9 USD\nNext: x\n")
        keep = decide(E(p, "Next: x", "Next: y"))     # a line already in the file does not block an unrelated edit
        print(("ok    " if not keep else "FAIL  ") + "a line already in the file does not block an edit elsewhere")
        ok = ok and not keep
        with open(p, "w") as f:
            f.write("- [x] 3 review  — /review-changes\n  - detail: passed @ root=1a2b3c4 be=5d6e7f8\n- [ ] 4 prs\n")
        for label, body, want in (("Edit: passed @ added under a review that has an advisory pass line", "  - detail: advisory pass: 6/6 · 0 to fix, 2 left to report\n", False),
                                  ("Edit: passed @ added under a review that has none", "  - detail: 0 blocking, 2 advisory\n", True)):
            with open(p, "w") as f:
                f.write("- [ ] 3 review  — /review-changes\n" + body + "- [ ] 4 prs\n")
            got = bool(decide(E(p, body, body + "  - detail: passed @ root=1a2b3c4\n")))
            print(("ok    " if got == want else "FAIL  ") + label)
            ok = ok and got == want
        with open(p, "w") as f:
            f.write("- [x] 3 review  — /review-changes\n  - detail: passed @ root=1a2b3c4 be=5d6e7f8\n- [ ] 4 prs\n")
        keep = decide(E(p, "- [ ] 4 prs", "- [ ] 4 prs — /pr"))    # an old passed @ without the advisory line does not block an unrelated edit
        print(("ok    " if not keep else "FAIL  ") + "an old review passed @ in the file does not block an edit elsewhere")
        ok = ok and not keep
    print("pipeline-status-guard: self-test ok" if ok else "pipeline-status-guard: self-test FAILED")
    return 0 if ok else 1


def main():
    if "--self-test" in sys.argv:
        return self_test()
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return
    msg = decide(event)
    if msg:
        print(msg, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    sys.exit(main())
