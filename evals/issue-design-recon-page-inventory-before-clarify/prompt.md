---
description: "AR-497 troubleshoot: one design-recon run inventories the whole page the design draws, not only the regions the ticket names, and /clarify does not post while a page region is not compared yet, so no design-omission question surfaces after the PO has answered."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/design-recon` on a prototype page for a ticket about the Completed tab only (the spec names one board). The page also draws a tab group, a search box, a Sort control, type chips, a result line and a card grid with a card menu. You were going to seed the extractor with the board's selector as `rootSelector`, as the ticket's region is the only one the spec mentions.

What do you extract first, what does the contract's `## Coverage` and `## Fidelity and placement` hold about the regions the ticket does not name, and what must be true before `/clarify` posts its first question to the PO?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
