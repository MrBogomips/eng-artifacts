---
type: regex
pattern: "\\bNotifiche\\b"
flags: i
match: contains
target: { source: file, path: sequence-diagram.html }
---
