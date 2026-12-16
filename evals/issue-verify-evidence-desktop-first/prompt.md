---
description: "Evidence draft for visible-claim FE requirements: a check with pictures at 1280, 768 and 375 embeds the 1280 one in its behaviour row; a second visible-claim row with no picture is retaken or the draft is refused, never shipped as quoted text only."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

/verify has passed AR-701 and is writing its Feature evidence draft. REQ-016 ("a learner can view the certificate, download a PDF, copy a link") is a visible-claim FE requirement; its evidence folder `.shipkit/evidence/AR-701/` holds `x-1280.png`, `x-768.png` and `x-375.png` of the same screen. REQ-015 ("framework name and date in the footer") is also a visible claim, and the folder holds no picture of it yet, only the footer text read from the DOM. Part A did not run.

Say what the REQ-016 and REQ-015 rows carry in the draft, and what happens to the draft. Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
