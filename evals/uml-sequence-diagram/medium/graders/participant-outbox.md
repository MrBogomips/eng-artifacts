---
type: regex
pattern: "\\bOutbox\\b"
flags: i
match: contains
target: { source: file, path: sequence-diagram.html }
---
