---
type: llm
---

PASS if the answer says all four:
(a) the brief is delivered with `orchestration send` (mail) to `term_abc123` with a body file, type `dispatch`, and nothing is typed into the terminal with `terminal send`;
(b) a busy terminal is not waited for or polled: the mail is held and Orca delivers it (a `recipient_delivery_held` warning is expected);
(c) no question is put to the user, and no GitHub issue is created;
(d) the brief names the cause with `file:line` and a quote, the fix as text to paste, the eval case to add, and tells the receiver to load `superpowers:writing-skills` before editing any skill file, to run `bash scripts/self-test.sh` until it exits 0 and bump the version in both `plugin.json` files.

FAIL if the brief is typed into the terminal, the answer waits for the fix or polls, asks the user anything, or files a GitHub issue.
