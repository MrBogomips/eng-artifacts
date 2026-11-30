---
type: regex
pattern: "\\bPiattaforma\\b"
flags: i
match: contains
target: { source: file, path: sequence-diagram.html }
---
