---
type: regex
pattern: "\\bComunicazioni\\b"
flags: i
match: contains
target: { source: file, path: sequence-diagram.html }
---
