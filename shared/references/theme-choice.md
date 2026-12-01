# Choosing the project's theme

The skill sends you here in three cases: `project_theme.py get` printed nothing (exit 3, the project has not chosen a theme yet), `get` failed (exit 1, the recorded theme file no longer exists: say so), or the user asks to change the project's theme from now on. In each case, pick the theme as below, produce the page, then record it.

## Pick the theme

1. If the request names a theme (`default`, `alt`, or a theme file), that is the answer: do not ask.
2. Otherwise, if you can ask the user, ask one question before producing the page: which theme the project's artifacts use, with three choices: `default` (system fonts, recommended), `alt` (solid header bands, Google Fonts), or the path of a theme file kept in the project. Say which file the answer will be recorded in: `AGENTS.md` when the project has one, else `CLAUDE.md`, created when missing.
3. If you cannot ask (no tool to ask the user, or a headless or evaluation run): use `default`, produce the page and stop here; never run `set`, so such runs leave the project untouched.

## Produce, then record

Produce the page with the answer (`--theme <default|alt|path>`), then record it:

```
python3 "${CLAUDE_PLUGIN_ROOT}/shared/scripts/project_theme.py" set <theme>
```

Record only after the page was produced: the assembler is what checks a theme's tokens, so a theme it rejects is never written.

- The assembler rejects the theme (missing tokens, no such file): show the user what it listed, ask for another theme, and write nothing.
- `set` exits 1 for a theme file outside the project: the page stands, nothing is recorded; tell the user the file must be inside the project to be recorded.
- Report which theme was used and the file `set` printed (and that it was created, when it says so).
