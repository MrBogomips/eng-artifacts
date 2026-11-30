---
type: regex
pattern: "\\bDatabase\\b"
flags: i
match: contains
target: { source: file, path: sequence-diagram.html }
---
