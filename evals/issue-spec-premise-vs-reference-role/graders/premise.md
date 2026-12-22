---
type: llm
---

PASS if the answer does all of: (1) writes an `open-question.md` item tagged `[ticket-premise]`, in business language, that says what admins see today and what the ticket adds, and asks the PO whether it is wanted and for which role; (2) marks the built-in frameworks requirement `blocked on OQ-N` and says the menu-entry part (managers getting the page as it is) proceeds unblocked; (3) asks the dev nothing about where or how the built-in list is placed or assembled.
FAIL if it specs the built-in rows or Duplicate as an unblocked requirement; asks the dev where or how the built-in list is assembled; decides for the PO; tags the item `[design-omission]` or `[ticket-conflict]`; or uses table, field or endpoint names in the PO item.
