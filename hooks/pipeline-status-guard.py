#!/usr/bin/env python3
"""PreToolUse hook: a `Status:` or `Next:` line written to `.shipkit/pipeline-<KEY>.md` never carries a cost figure or a cost word (AR-581).

A coordinator that lost references/cost-notice.md in a /compact wrote `Status: waiting-user · verify not started: session cost 175 USD, user decides` and stopped before /verify.
The rule ("cost is never a stop, never in a report") lives in skills and survives only while someone reads it; this hook holds in every session, loaded or not.

Blocked: a Write / Edit / MultiEdit of a `.shipkit/pipeline-*.md` file that ADDS a line starting `Status:` or `Next:` (optionally after `- `) which matches
USD, a dollar amount, `cost`, `expensive` or `tốn`. A line already in the file is left alone, so an old line never blocks an unrelated edit.
stdin: the hook JSON (tool_name, tool_input). Exit 0 = allow; exit 2 = block, the reason on stderr goes to the model.
Usage: python3 -I pipeline-status-guard.py [--self-test]
"""
import json, os, re, sys, tempfile

TARGET = re.compile(r"(?:^|/)\.shipkit/pipeline-[^/]+\.md$")
LINE = re.compile(r"^\s*(?:[-*]\s*)?(?:Status|Next):", re.I)
COST = re.compile(r"USD|\$\s?\d|\bcosts?\b|expensive|tốn", re.I)
MSG = ("shipkit pipeline-status-guard: blocked — a `Status:` / `Next:` line of the pipeline state file carries a cost word or figure ({line!r}). "
       "Cost is never a stop and never in a report (references/cost-notice.md): delete the cost part, and if the run is stopping, write the real reason "
       "(a gate, a failed stage, a pending reply) or no stop at all and run the stage.")


def bad_lines(new_text, old_text=""):
    old = set(old_text.splitlines())
    return [l.strip() for l in new_text.splitlines() if l not in old and LINE.match(l) and COST.search(l)]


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
    if tool not in ("Write", "Edit", "MultiEdit") or not TARGET.search(path.replace("\\", "/")):
        return None
    old = read(path)
    bad = bad_lines(resulting(tool, ti, old), old)
    return MSG.format(line=bad[0]) if bad else None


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
            ("another tool", {"tool_name": "Bash", "tool_input": {"command": "echo cost"}}, False),
        ]
        for label, ev, want in cases:
            got = bool(decide(ev))
            print(("ok    " if got == want else "FAIL  ") + label)
            ok = ok and got == want
        with open(p, "w") as f:
            f.write("Status: waiting-user · old line, cost 9 USD\nNext: x\n")
        keep = decide(E(p, "Next: x", "Next: y"))     # a line already in the file does not block an unrelated edit
        print(("ok    " if not keep else "FAIL  ") + "a line already in the file does not block an edit elsewhere")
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
