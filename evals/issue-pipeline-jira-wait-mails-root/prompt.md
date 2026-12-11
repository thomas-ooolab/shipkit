---
description: "A coordinator that posted a Jira comment and waits for the PO's answer writes an 'Awaiting: jira comment' line in the pipeline file and mails the root '<KEY> awaiting reply' with channel jira:<KEY>."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

I am the coordinator of AR-497 in its own worktree, with `.shipkit/root-coordinator.md` (run: run_9, root_terminal: term_root). /clarify just posted Jira comment 47480 tagging the PO Linh Tran (acc-linh) with the open questions, and the pipeline file says "Status: waiting-user · clarify asked on Jira comment 47480", "Next: /run-pipeline AR-497 auto".

Besides the Status line, what do I write in the pipeline file and what do I send to the root? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
