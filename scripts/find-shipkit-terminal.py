#!/usr/bin/env python3
"""Find the Orca terminal running a claude agent in the shipkit source repo, for /troubleshoot to mail its brief to.

Usage: python3 -I scripts/find-shipkit-terminal.py [--repo-name shipkit] [--self-test]
Reads `orca repo list|terminal list|agent list --json` (ORCA = $ORCA_CLI_COMMAND, else `orca`) and prints, on stdout:
  RESULT=found|none|self|no-repo    then HANDLE= WORKTREE= STATE= REPO_ID= REPO_PATH= CANDIDATES=  (those that are known)
Exit: 0 found · 10 the repo is in Orca but has no claude terminal other than the caller's · 11 the repo is not in Orca ·
      12 the only claude terminal is the caller's own (ORCA_TERMINAL_HANDLE) · 14 Orca unreachable or an unreadable answer.
A terminal that is not working is preferred; among those, the one on the repo's own checkout, then the first listed.
"""
import json, os, subprocess, sys

def orca(*args):
    cmd = (os.environ.get("ORCA_CLI_COMMAND") or "orca").split() + list(args) + ["--json"]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return json.loads(out.stdout)["result"]

def pick(repos, terminals, agents, me, name):
    """-> (exit code, fields). repos/terminals/agents are the `result` payloads of the three `list` commands."""
    repo = next((r for r in repos if name in (r.get("displayName"), r.get("name"))), None)
    if repo is None:
        return 11, {"RESULT": "no-repo"}
    rid, rpath = repo["id"], repo.get("path", "")
    state = {(a.get("worktreeId"), a.get("title")): a.get("state", "") for a in agents
             if a.get("kind") == "terminal" and a.get("agent") == "claude"}
    mine = [t for t in terminals if str(t.get("worktreeId", "")).startswith(rid + "::")
            and (t["worktreeId"], t.get("title")) in state]
    others = [t for t in mine if t["handle"] != me]
    base = {"REPO_ID": rid, "REPO_PATH": rpath}
    if not others:
        return (12, {"RESULT": "self", **base}) if mine else (10, {"RESULT": "none", **base})
    best = min(others, key=lambda t: (state[(t["worktreeId"], t.get("title"))] == "working", t.get("worktreePath") != rpath))
    return 0, {"RESULT": "found", "HANDLE": best["handle"], "WORKTREE": best["worktreeId"],
               "STATE": state[(best["worktreeId"], best.get("title"))], "CANDIDATES": len(others), **base}

def self_test():
    repos = [{"id": "R1", "displayName": "shipkit", "path": "/p/shipkit"}, {"id": "R2", "displayName": "other", "path": "/p/o"}]
    t = lambda h, wid, path, title: {"handle": h, "worktreeId": wid, "worktreePath": path, "title": title}
    a = lambda wid, title, st, ag="claude": {"kind": "terminal", "agent": ag, "state": st, "worktreeId": wid, "title": title}
    terms = [t("T1", "R1::/p/shipkit", "/p/shipkit", "main"), t("T2", "R1::/w/fix", "/w/fix", "fix"), t("T3", "R2::/p/o", "/p/o", "o")]
    ags = [a("R1::/p/shipkit", "main", "working"), a("R1::/w/fix", "fix", "done"), a("R2::/p/o", "o", "done")]
    code, f = pick(repos, terms, ags, "me", "shipkit")
    assert (code, f["HANDLE"], f["CANDIDATES"]) == (0, "T2", 2), (code, f)                          # idle beats working
    assert pick(repos, terms, [a("R1::/p/shipkit", "main", "done"), a("R1::/w/fix", "fix", "done")], "me", "shipkit")[1]["HANDLE"] == "T1"  # own checkout beats a worktree
    assert pick(repos, terms, ags, "T2", "shipkit")[1]["HANDLE"] == "T1"                            # the caller is never the target
    assert pick(repos, terms, ags, "T1", "shipkit")[1]["HANDLE"] == "T2"
    assert pick(repos, terms[:1], ags, "T1", "shipkit")[0] == 12                                    # only the caller itself
    assert pick(repos, terms, [a("R1::/p/shipkit", "main", "done", "cursor")], "me", "shipkit")[0] == 10   # no claude agent there
    assert pick(repos, terms[2:], ags, "me", "shipkit")[0] == 10 and pick(repos, terms, ags, "me", "nope")[0] == 11
    print("find-shipkit-terminal: self-test ok")

def main():
    if "--self-test" in sys.argv:
        return self_test()
    name = sys.argv[sys.argv.index("--repo-name") + 1] if "--repo-name" in sys.argv else "shipkit"
    try:
        repos = orca("repo", "list")
        repos = repos.get("repos", repos) if isinstance(repos, dict) else repos
        terminals = orca("terminal", "list")["terminals"]
        agents = orca("agent", "list")["agents"]
    except Exception as e:
        print(f"RESULT=unreachable\nWHY={type(e).__name__}: {e}")
        sys.exit(14)
    code, fields = pick(repos, terminals, agents, os.environ.get("ORCA_TERMINAL_HANDLE", ""), name)
    print("\n".join(f"{k}={v}" for k, v in fields.items()))
    sys.exit(code)

main()
