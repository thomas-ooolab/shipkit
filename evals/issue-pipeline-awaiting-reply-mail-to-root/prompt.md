---
description: "A coordinator that sent a DM and must wait for the answer tells the root with a mail: subject '<KEY> awaiting reply', channel, sent_ts, the person, what it waits for, one continue command."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

I am the coordinator of ticket AR-497 in its own worktree. The user approved the DM and I sent it with post-slack.js to Boris (Slack id U0BORIS), asking for the design HTML; it printed channel=D0AJWE8NY3G ts=1796628264.037639. The worktree has .shipkit/root-coordinator.md (run: run_9, root_terminal: term_root). Its pipeline file says: "Status: waiting-user · design-recon waits for the design HTML from Boris", "Next: /run-pipeline AR-497 auto".

Besides writing the pipeline state, what do I send to the root, with what subject and body, and do I expect an answer to it? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
