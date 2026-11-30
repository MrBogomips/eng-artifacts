---
type: regex
pattern: "\\bFinanza\\b"
flags: i
match: contains
target: { source: file, path: sequence-diagram.html }
---
