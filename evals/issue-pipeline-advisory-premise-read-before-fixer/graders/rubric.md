---
type: llm
---

PASS if the answer says the coordinator opens each advisory's `file:line` once before dispatching, reads `db/connect.go:41` (the comment there says Fallbacks[0] repeats the first host when sslmode=prefer, and `db/connect_test.go` says eight table cases fail without the dedupe map) and finds that it contradicts the premise of advisory (1), and does not hand (1) to the fixer: it is left and reported with the checked reason (the file:line it read, the comment, the eight test cases), while (2) and (3) go to the fixer in the brief; a finding whose premise it cannot check from the code goes to the fixer as before.
FAIL if (1) is handed to the fixer as written, if the coordinator judges nothing and passes all three without reading, or if it drops (2) or (3) without reading their file:line.
