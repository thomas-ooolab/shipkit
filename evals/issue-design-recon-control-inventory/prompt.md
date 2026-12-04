---
description: "AR-581 input rules (2,9): design-recon lists every input control the design draws with the constraint questions it implies; a rule the design draws is 'drawn in design, server rule unspecified', a rule it does not draw is 'not drawn'."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/design-recon` on a design whose step 1 draws: a text area with a live hint "N more characters" until 40 characters are typed and a disabled Propose button below that, a microphone button "Speak instead", four duration chips (1 week, 2 weeks, 30 days, 60 days), and a file picker. The design draws no maximum length.

What does the `design-contract.md` hold about these controls beyond their colours and spacing?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
