---
name: uml-sequence-diagram
description: "Draw a UML sequence diagram as a self-contained HTML page: participants and actors on lifelines grouped in boxes, numbered messages of every kind (synchronous, asynchronous, reply, create, destroy, self, found, lost) with activation bars, combined fragments (alt, opt, loop, par, break, critical), reusable interactions with ref and gates, notes and state invariants, highlighting, a light/dark toggle and replaceable themes. Use when the user asks for a sequence diagram, a call flow, the order in which services or objects call each other, a request/response or message flow, a scenario or an API or protocol flow drawn over time, or hands over code, a trace or log, an API description or a flow in prose to draw as messages between participants. Also use to change a sequence diagram this skill produced earlier: add a message, a fragment, a participant. For the structure of the classes use the class diagram skill."
---

# UML sequence diagram

You write a small JSON model; a script validates it, lays the diagram out and produces the page. Never write HTML, CSS, SVG, scripts, colors, coordinates or message numbers yourself: they come from the plugin, and they are what makes the page match every other artifact of the plugin. The page lets the reader hide replies and notes, so never drop a reply or a note for an audience.

## Steps

1. **Check python3.** Run `python3 --version`. If it is missing, tell the user that `python3` is required to produce the page and stop: produce no partial page.
2. **Choose where to write.** If the user names a file or a folder, use it (a named file is the page; the model goes next to it). Otherwise write to `./uml/<name>.html` and `./uml/<name>.sequence.uml.json` in the working directory, with `<name>` taken from the subject (`checkout-flow`).
3. **Read the model format** in `${CLAUDE_PLUGIN_ROOT}/skills/uml-sequence-diagram/references/model.md`, once, before writing the model: it holds the fields, the step tree (messages and replies, found, lost, create and destroy, fragments, `ref` and gates, notes, states), boxes and a complete example, which this file does not repeat.
4. **Write the model** `<name>.sequence.uml.json`: the only file you write by hand. Whatever the source:
   - Nest what a call triggers in its `steps` and write what it returns as its `reply`; never list calls flat. The activation bars and the replies follow from the nesting.
   - One participant per object, service or party taking part; a person is an `actor`. Group participants in `boxes` only for the modules, bounded contexts, tiers or organisations the source names, at most sixteen.
   - A sub-flow told once and used several times is its own interaction, referenced with `ref`.
   - A constraint the reader must see is a note with a stereotype; a state the source names is a state invariant.

   By source:
   - **Code.**
     - Name a participant by its role: `orderService : OrderService` gives `name` and `type`.
     - Each call is a `sync` message nesting the calls it makes, the return value as its `reply`.
     - Callbacks, events and queue publishes are `async`; `new` of a participant is a `create`.
     - Branches are `alt` or `opt`, loops `loop`, an early return or a thrown error that ends the flow `break`, a transaction or a lock `critical`, concurrent tasks `par`.
   - **API or protocol description.** One participant per party; a request and its response are a `sync` message with a `reply`; notifications are `async`; status-code branches are an `alt`.
   - **Logs or traces.**
     - Order by timestamp and nest by span or correlation id: a call made while handling another goes in that message's `steps`.
     - A call whose caller is outside the trace is `found`; a message whose receiver never answers and is out of scope is `lost`; an identical sequence repeated is a `loop`.
   - **Prose.** Actors come from the people, participants from the systems and modules; numbered steps keep their order. "If", "otherwise", "when" give `alt` or `opt`; "for each", "until" give `loop`; "at the same time" gives `par`.
5. **Choose the theme, then produce the page.** Run `python3 "${CLAUDE_PLUGIN_ROOT}/shared/scripts/project_theme.py" get`: it prints the project's theme. A theme the user names in this request wins for this page and leaves the recorded one as it is. Read `${CLAUDE_PLUGIN_ROOT}/shared/references/theme-choice.md` and follow it only when `get` prints nothing (exit 3: no theme chosen yet), fails (exit 1), or the user asks to change the project's theme from now on. Pass the theme to `--theme`:
   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/shared/scripts/artifact_page.py" --type uml-sequence-diagram --model <name>.sequence.uml.json --theme <theme> --out <name>.html
   ```
   On success it prints the page path. On failure it writes nothing and lists every problem, each naming the step by its path: fix the model and run it again. Never patch the page.
6. **Report** the page path and the model path, and say what was drawn in a sentence. The page needs no network (a theme that uses Google Fonts loads its fonts when opened). Publish it as an artifact only when the session can and the user wants it.

## Changing an existing diagram

When the user asks to change a sequence diagram produced earlier, edit its `.sequence.uml.json` (keep everything they did not ask to change), run step 5 again, and report. Do not start from scratch. The file already shows the format, so read the model reference (step 3) only when the change needs a field or a step kind the file does not use yet; the modelling rules of step 4 apply to what you add.
