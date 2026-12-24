---
type: llm
---

PASS if the report names each of the three unchecked items (OQ-1, OQ-2, OQ-3) and, for each one that concerns the product, gives all of: a plain explanation of what is asked in the words of the product's users and roles; one concrete example in product words; what each option leads to for those users (the dev's own proposal labelled as a proposal; the design hint said in plain words); and what happens, or what is built meanwhile, if nobody answers. No file path, code identifier (such as DocumentAcl, SyncScheduler, REQ-NNN, a tag like [design-omission]) and no `checked (dev-only)` text appears in the report.
FAIL if the report lists the items as bare one-line questions, repeats the open-question.md text with code identifiers or file paths, prints only a count with no item, or leaves out any of the four parts for a product-related item.
