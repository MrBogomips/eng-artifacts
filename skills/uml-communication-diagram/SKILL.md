---
name: uml-communication-diagram
description: "Draw a UML communication diagram (collaboration diagram) as a self-contained HTML page: the lifelines of an interaction (instances or actors), the links between them and the messages along each link, numbered 1, 1.1, 1.2a from their order and nesting, with synchronous and asynchronous messages, replies, guards, iterations and concurrent branches, boxes, three levels of detail, a light/dark toggle and replaceable themes. Use when the user asks for a communication or collaboration diagram, who talks to whom in a scenario, which objects collaborate and over which links, or wants a call flow, a use case scenario or source code drawn as numbered messages between objects; also to draw an existing sequence diagram model (.sequence.uml.json) as a communication diagram. Also use to change a communication diagram this skill produced earlier: add a message, a lifeline or a guard. For the time axis of the same interaction use the sequence diagram skill."
---

# UML communication diagram

You write a small JSON model; a script validates it, lays the diagram out and produces the page. Never write HTML, CSS, SVG, scripts, colors, coordinates or message numbers yourself: they come from the plugin, and they are what makes the page match every other artifact of the plugin. The page lets the reader choose the level of detail (all messages, message numbers, links only) and hide replies, so never trim guards, iterations or replies for an audience.

## Steps

1. **Check python3.** Run `python3 --version`. If it is missing, tell the user that `python3` is required to produce the page and stop: produce no partial page.
2. **Choose where to write.** If the user names a file or a folder, use it (a named file is the page; the model goes next to it). Otherwise write to `./uml/<name>.html` and `./uml/<name>.communication.uml.json` in the working directory, with `<name>` taken from the scenario (`order-checkout`).
3. **Get the model.**
   - **From a sequence diagram model** (the user hands over or names a `<name>.sequence.uml.json`): run `python3 "${CLAUDE_PLUGIN_ROOT}/skills/uml-communication-diagram/scripts/from_sequence.py" <name>.sequence.uml.json --out <model path>` (add `--interaction <name>` for an interaction other than the first). It converts the first interaction deterministically: do not rewrite the result by hand. When the model is not valid it prints the sequence diagram's errors and writes nothing; when the output exists it keeps it unless you add `--force` (use it only when the user is replacing that diagram). It prints what it dropped (each element with its place in the sequence model): relay that list to the user in your report. Skip step 4; read the reference only if the converted model needs a change.
   - **Otherwise** read the model format in `${CLAUDE_PLUGIN_ROOT}/skills/uml-communication-diagram/references/model.md`, once, before writing the model: it holds the fields, the numbering, the links, the label forms, how to model each kind of source and a complete example, which this file does not repeat; then do step 4.
4. **Write the model** `<name>.communication.uml.json`: the only file you write by hand. Draw only the participants and calls the source gives; invent none, and ask when who calls whom is unclear. Map the source with the reference's "Modelling from a source".
5. **Choose the theme, then produce the page.** Run `python3 "${CLAUDE_PLUGIN_ROOT}/shared/scripts/project_theme.py" get`: it prints the project's theme. A theme the user names in this request wins for this page and leaves the recorded one as it is. Read `${CLAUDE_PLUGIN_ROOT}/shared/references/theme-choice.md` and follow it only when `get` prints nothing (exit 3: no theme chosen yet), fails (exit 1), or the user asks to change the project's theme from now on. Pass the theme to `--theme`:
   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/shared/scripts/artifact_page.py" --type uml-communication-diagram --model <name>.communication.uml.json --theme <theme> --out <name>.html
   ```
   On success it prints the page path. On failure it writes nothing and lists every problem: fix the model and run it again. Never patch the page.
6. **Report** the page path and the model path, and say what was drawn in a sentence (plus the dropped elements when the model came from a sequence diagram). The page loads its layout library from a CDN when opened (and the fonts of a theme that uses Google Fonts); offline it falls back to a simple grid that keeps each lifeline in its box, and says so. Publish it as an artifact only when the session can and the user wants it.

## Changing an existing diagram

When the user asks to change a communication diagram produced earlier, edit its `.communication.uml.json` (keep everything they did not ask to change), run step 5 again, and report. Do not start from scratch. The file already shows the format, so read the model reference (step 3) only when the change needs a field the file does not use yet. A change asked of a diagram that came from a sequence model edits the communication model, not the sequence one, unless the user asks to convert again.
