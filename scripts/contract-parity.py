#!/usr/bin/env python3
"""Deterministic FE/BE contract-parity check (no model): one-sided limits, enums and constants (AR-581, references/input-rules.md E).

Usage: python3 -I scripts/contract-parity.py --api <api.yml> [--fe <file>...] [--be <file>...] [--self-test]
Prints one `contract-parity: <kind> <detail>` line per finding; exit 0 none · 1 findings · 2 bad usage.
Kinds: enum-missing (api.yml string field with maxLength and no enum, while an FE file has an array literal of strings) ·
min-missing (FE `.length < N` / `>= N` with no api.yml minLength N and no handler comparison with N) · constant-mismatch (two constants
of the same concept, e.g. MAX_BRIEF and BRIEF_MAX_CHARS, with different values).
"""
import re, sys
from pathlib import Path

# shortcut: api.yml is read line by line (property key, then its minLength / maxLength / enum), not parsed as YAML; upgrade when a spec uses $ref'd or anchored schemas.
def api_fields(text):
    fields, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^(\s*)([A-Za-z_][\w.-]*):\s*$", line)
        if m:
            cur = fields.setdefault(m.group(2), {})
            continue
        if cur is None:
            continue
        for key in ("minLength", "maxLength"):
            m = re.match(rf"^\s*{key}:\s*(\d+)", line)
            if m: cur[key] = int(m.group(1))
        if re.match(r"^\s*enum:", line): cur["enum"] = True
        if re.match(r"^\s*type:\s*string", line): cur["string"] = True
    return fields

def fe_arrays(texts):
    out = []
    for t in texts:
        for m in re.finditer(r"\[\s*((?:['\"][^'\"\n]+['\"]\s*,?\s*){2,})\]", t):
            out.append(re.findall(r"['\"]([^'\"\n]+)['\"]", m.group(1)))
    return out

def fe_minimums(texts):
    return {int(m.group(1)) for t in texts for m in re.finditer(r"\.length\s*(?:<|>=)\s*(\d+)", t)}

def constants(texts):
    pat = r"\b([A-Z][A-Z0-9_]*(?:MAX|MIN|LIMIT)[A-Z0-9_]*|(?:MAX|MIN|LIMIT)[A-Z0-9_]*)\s*(?::\s*\w+)?\s*=\s*([\d_,]+)\b"
    return [(m.group(1), int(re.sub(r"[_,]", "", m.group(2)))) for t in texts for m in re.finditer(pat, t)]

def concept(name):
    parts = name.split("_")
    skip = {"MAX", "MIN", "LIMIT", "LENGTH", "LEN", "CHARS", "CHARACTERS", "SIZE", "COUNT", "DEFAULT"}
    return ("MIN" if "MIN" in parts else "MAX", tuple(sorted(w for w in parts if w and w not in skip)))

def check(api_text, fe_texts, be_texts):
    out = []
    fields = api_fields(api_text)
    has_array = bool(fe_arrays(fe_texts))
    for name, f in fields.items():
        if f.get("string") and "maxLength" in f and "enum" not in f and has_array:
            out.append(f"contract-parity: enum-missing {name} is a string with maxLength {f['maxLength']} and no enum while the FE holds an option array")
    api_mins = {f["minLength"] for f in fields.values() if "minLength" in f}
    for n in sorted(fe_minimums(fe_texts)):
        be_has = any(re.search(rf"(?:<|>=|<=|>)\s*{n}\b", t) for t in be_texts)
        if n not in api_mins and not be_has:
            out.append(f"contract-parity: min-missing the FE compares a length with {n}; api.yml has no minLength {n} and no handler check")
    seen = {}
    for name, val in constants(fe_texts + be_texts):
        seen.setdefault(concept(name), {}).setdefault(val, []).append(name)
    for (kind, words), vals in seen.items():
        if words and len(vals) > 1:
            out.append(f"contract-parity: constant-mismatch {kind} {' '.join(w.lower() for w in words)}: " + ", ".join(f"{'/'.join(sorted(set(n)))}={v}" for v, n in sorted(vals.items())))
    return out

def self_test():
    api = "properties:\n  time:\n    type: string\n    maxLength: 20\n  brief:\n    type: string\n"
    fe = ["const CHIPS = ['1 week','2 weeks','30 days','60 days']\nif (brief.trim().length < 40) return\nconst MAX_BRIEF = 8000\n"]
    be = ["const BRIEF_MAX_CHARS = 4000\nif (!brief) throw 1\n"]
    kinds = {l.split()[1] for l in check(api, fe, be)}
    assert kinds == {"enum-missing", "min-missing", "constant-mismatch"}, kinds
    ok_api = "properties:\n  time:\n    type: string\n    enum: [a]\n  brief:\n    type: string\n    minLength: 40\n"
    clean = check(ok_api, ["if (x.length < 40) return\nconst MAX_BRIEF = 8000\n"], ["const BRIEF_MAX_CHARS = 8000\n"])
    assert clean == [], clean
    print("contract-parity self-test ok")
    return 0

def main(argv):
    if "--self-test" in argv: return self_test()
    opts, cur = {"--api": [], "--fe": [], "--be": []}, None
    for a in argv:
        if a in opts: cur = a
        elif cur: opts[cur].append(a)
        else: print(__doc__); return 2
    if len(opts["--api"]) != 1: print(__doc__); return 2
    read = lambda paths: [Path(p).read_text(errors="replace") for p in paths]
    lines = check(read(opts["--api"])[0], read(opts["--fe"]), read(opts["--be"]))
    print("\n".join(lines))
    return 1 if lines else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
