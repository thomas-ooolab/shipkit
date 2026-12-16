#!/usr/bin/env python3
"""SessionStart hook (matcher `compact`): after a /compact, say once that a shipkit pipeline is running and which rules to read again.

A /pr review loop that ran for hours lost loop-rules.md §4 and §7 in a compaction and put a "run it now or wait?" menu to the user. The rule survives only
while someone reads it; this hook points the resumed session back to it. When a `.shipkit/pipeline-*.md` in the cwd has a `Status: running` line it prints one
line of context; otherwise nothing. Always exit 0.
stdin: the hook JSON (cwd). Usage: python3 -I compact-rules-reminder.py [--self-test]
"""
import glob, json, os, re, sys, tempfile

RUNNING = re.compile(r"^\s*(?:[-*]\s*)?Status:\s*running\b", re.I | re.M)
ROOT = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def reminder(cwd):
    for path in sorted(glob.glob(os.path.join(cwd, ".shipkit", "pipeline-*.md"))):
        try:
            with open(path, encoding="utf-8") as f:
                if RUNNING.search(f.read()):
                    return (f"A shipkit pipeline is running ({os.path.relpath(path, cwd)}): read "
                            f"`{ROOT}/skills/run-pipeline/loop-rules.md` §3 §4 §5 §7 before any action.")
        except OSError:
            continue
    return ""


def self_test():
    with tempfile.TemporaryDirectory() as d:
        assert reminder(d) == ""
        os.makedirs(os.path.join(d, ".shipkit"))
        p = os.path.join(d, ".shipkit", "pipeline-AR-1.md")
        open(p, "w").write("Status: waiting-user · 1 open question\n")
        assert reminder(d) == ""
        open(p, "w").write("# AR-1\nStatus: running\n")
        out = reminder(d)
        assert "pipeline-AR-1.md" in out and "§3 §4 §5 §7" in out and "\n" not in out, out
    print("compact-rules-reminder: self-test ok")


def main():
    if "--self-test" in sys.argv:
        return self_test()
    try:
        cwd = json.load(sys.stdin).get("cwd") or os.getcwd()
    except (ValueError, AttributeError):
        cwd = os.getcwd()
    try:
        out = reminder(cwd)
    except Exception:
        out = ""
    if out:
        print(out)


if __name__ == "__main__":
    main()
