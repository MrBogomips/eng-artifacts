---
type: regex
pattern: "\\bScadenzario\\b"
flags: i
match: contains
target: { source: file, path: sequence-diagram.html }
---
