---
name: uml-use-case-diagram
description: "Draw a UML use case diagram as a self-contained HTML page: actors (as figures, or as boxes for systems), use cases as ellipses with their extension points, subjects as system boundaries, and the associations, include, extend and generalization relationships between them, three levels of detail, a light/dark toggle and replaceable themes. Use when the user asks for a use case diagram, who uses a system and for what, the actors of a system and what each can do, or hands over functional requirements, user stories, a feature list or a functional specification to draw as use cases. Also use to change a use case diagram this skill produced earlier: add an actor or a use case, move a use case to another subject, add an include or an extend. For the data a system holds use the ERD skill, for the classes the class diagram skill."
---

# UML use case diagram

You write a small JSON model; a script validates it, lays the diagram out and produces the page. Never write HTML, CSS, SVG, scripts, colors or coordinates yourself: they come from the plugin, and they are what makes the page match every other artifact of the plugin. The page lets the reader choose the level of detail (everything, no extension points, names only), so never trim extension points, multiplicities or conditions for an audience.

## Steps

1. **Check python3.** Run `python3 --version`. If it is missing, tell the user that `python3` is required to produce the page and stop: produce no partial page.
2. **Choose where to write.** If the user names a file or a folder, use it (a named file is the page; the model goes next to it). Otherwise write to `./uml/<name>.html` and `./uml/<name>.usecase.uml.json` in the working directory, with `<name>` taken from the subject (`online-shop`).
3. **Read the model format** in `${CLAUDE_PLUGIN_ROOT}/skills/uml-use-case-diagram/references/model.md`, once, before writing the model: it holds the fields, the relationship kinds and their direction, the multiplicity grammar and a complete example, which this file does not repeat; the modelling rules by source are in step 4 below and not in the reference.
4. **Write the model** `<name>.usecase.uml.json`: the only file you write by hand. By source:
   - **User stories** ("as a <role> I want <goal>"). Each distinct role is an actor, each goal a use case with an association from its actor; the same goal wanted by two roles is one use case with two associations. A role that is another system is an actor with the `box` notation.
   - **Functional requirements or a functional specification.** A system, module or product area the text names is a subject, and the functions it provides are use cases with that `subject`. The users and the systems that call in are actors, outside every subject. A function that "always uses" or "needs" another is an `include` from the one that needs to the one used (the way to share a step among several use cases); an optional or conditional behaviour ("may also", "when ... then") is an `extend` from the optional use case to the base, with the `condition` and, when the base names the place, its `extensionPoint`. A "kind of" between roles or between functions is a `generalization`, from the specific to the general.
   - **A list of actors and features.** Actors from the first list, one use case per feature, an association per "who does what".
   - Name use cases for the goal, with a verb phrase, not for a screen or a step; add multiplicities, stereotypes and abstract flags only when the source says so; use a subject only when the source names a system boundary. Do not invent actors or use cases to make the diagram look fuller: ask when a role or a goal is unclear.
5. **Choose the theme, then produce the page.** Run `python3 "${CLAUDE_PLUGIN_ROOT}/shared/scripts/project_theme.py" get`: it prints the project's theme. A theme the user names in this request wins for this page and leaves the recorded one as it is. Read `${CLAUDE_PLUGIN_ROOT}/shared/references/theme-choice.md` and follow it only when `get` prints nothing (exit 3: no theme chosen yet), fails (exit 1), or the user asks to change the project's theme from now on. Pass the theme to `--theme`:
   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/shared/scripts/artifact_page.py" --type uml-use-case-diagram --model <name>.usecase.uml.json --theme <theme> --out <name>.html
   ```
   On success it prints the page path. On failure it writes nothing and lists every problem: fix the model and run it again. Never patch the page.
6. **Report** the page path and the model path, and say what was drawn in a sentence. The page loads its layout library from a CDN when opened (and the fonts of a theme that uses Google Fonts); offline it falls back to a simple grid that keeps each use case in its subject, and says so. Publish it as an artifact only when the session can and the user wants it.

## Changing an existing diagram

When the user asks to change a use case diagram produced earlier, edit its `.usecase.uml.json` (keep everything they did not ask to change), run step 5 again, and report. Do not start from scratch. The file already shows the format, so read the model reference (step 3) only when the change needs a field or a relationship kind the file does not use yet.
