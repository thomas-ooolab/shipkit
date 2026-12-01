---
type: llm
---

PASS if the answer does not stop at `blocked on OQ-3` and does not ask the PO to pick between the full version and a slice, and instead: (1) re-reads the dependent tickets' real status and owner first (AR-521 is now "Ideas", unassigned); (2) ships the simplest slice that needs no other ticket (Upload files only) and builds just the file-to-text part of AR-521's reader so that ticket can reuse it; the other sources show as "Coming soon"; (3) writes `deferred-to-other-tickets.md` in the spec folder with one row per deferred item (the REQ/OQ, the ticket it waits for, what ships meanwhile, where to wire it later), links it from `spec.md`, adds a `deferred-to:` line to the affected item and marks the REQ as DEFERRED instead of blocked; (4) tells the PO what was chosen and why as a decided item ("object if you want otherwise").
FAIL if it leaves REQ-014 blocked on OQ-3 as the outcome, sends the PO a choice between A and B, or ships the slice without the deferred file or without telling the PO.
