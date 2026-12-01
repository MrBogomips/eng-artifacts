---
summary: UML communication diagram of lifelines, links and numbered messages (1, 1.1, 1.2a), from a description, code or an existing sequence model, drawn like the object and sequence diagrams
---

# uml-communication-diagram

Draws a UML communication diagram (also called collaboration diagram) from a description of who calls whom, a use case scenario, source code or a call trace, or from an existing sequence diagram model, and writes it as one self-contained HTML page that opens straight from disk. It shows the structure of an interaction (which objects talk, over which links) where the sequence diagram shows its time axis. The skill writes a small JSON model; a script validates it, lays the diagram out and assembles the page, so the look is the plugin's shared visual language, the same as the object and sequence diagrams', and never something the model improvises.

## What it produces

- **A page** `<name>.html`, drawn in the plugin's shared visual language:
  - lifelines as instance boxes (`name : Type` underlined in the band, stereotype chips) or, for an actor, the stick figure with its name under it;
  - boxes as labelled areas in the group colors, in order of first appearance, up to sixteen, the five colors cycling from the sixth; a lifeline outside every box is drawn neutral with a dashed outline;
  - links as solid lines between the lifelines that talk (one link per pair, drawn whether or not the model declares it; a loop for a self call), with hops where they cross;
  - the messages of a link beside its middle: a short arrow parallel to the link per direction and kind, the filled head for a synchronous message, the open arrowhead for an asynchronous one, dashed with the open arrowhead for a reply, and next to it the labels in number order, `1.2 [guard]: place(order)` or `1.3 *[each item]: reserve(item)`;
  - message numbers derived from order and nesting (`1`, `1.1`, `1.2a` for concurrent branches), never written in the model;
  - automatic layout and zoom (out, in, Fit, 1:1; Ctrl or Cmd with the wheel and a pinch zoom around the pointer, dragging the empty part pans);
  - **view options** in the page head: the level of detail (all messages, message numbers only, links only; keys `1`, `2`, `3`) and a Replies switch (key `r`) when the model has replies; changing either draws the diagram again for the new sizes;
  - a click on a lifeline, a link or a message pins its highlight (a lifeline lights its links, their messages and the lifelines at the other ends; a message lights its call path, the messages it is nested in and those nested in it with their arrows, links and lifelines); Esc, a second click or a click on empty space releases it, and Tab reaches a lifeline or a message and Enter pins it;
  - under the drawing, a legend of only what the page uses, a counts line (lifelines, links, boxes, messages per kind) and a messages table in number order (number, from, message, to, kind, guard or iteration, reply) linked to the drawing by highlighting;
  - a Dark mode toggle that starts from your system preference and remembers your choice.
- **A model** `<name>.communication.uml.json` beside it: plain data, the only file the skill writes by hand. It is what a later change edits, so the diagram can be revised without starting over.

By default both go to `./uml/` in the working folder; name a file or folder in the request to put them elsewhere.

## Inputs

| You give | The skill does |
|---|---|
| A description of a scenario ("the customer checks out, the page asks the order service, which ...") | one lifeline per participant, one message per call in order, the calls a service makes while handling a call nested under it |
| A use case scenario, source code or a call trace | the same: objects and services become lifelines, calls messages, a condition a guard, a loop an iteration, parallel work a concurrent step |
| A sequence diagram model (`<name>.sequence.uml.json`) | converts its first interaction (or the one you name) with `scripts/from_sequence.py`: participants become lifelines, a `loop` an iteration, an `opt`, `alt`, `break` or `critical` a guard, a `par` concurrent branches; notes, state invariants, `ref` frames, destroy, gates, found and lost messages and the other interactions are dropped and listed |
| A change request ("add a call from payments to the ledger") | edits the existing model and builds the page again |

## Options

Ask for them in the request.

- **Level of detail and replies.** Chosen on the page itself, not in the request: the skill never trims guards, iterations or replies for an audience.
- **Theme.** `default` (system fonts, pale header bands), `alt` (solid bands, Google Fonts), or the path of your own theme file. Asked once per project and recorded in its instructions file (`AGENTS.md`, else `CLAUDE.md`); a theme named in a request applies to that page only. Every theme works in light and dark.
- **Location.** A file or folder for the output.

## Example

```
Draw the communication diagram of this checkout: the customer calls the checkout page, which asks the
order service to place the order; the service reads the cart, reserves each line in the inventory, then
charges the payment gateway and notifies the mailer at the same time.
```

The skill writes `uml/<name>.communication.uml.json` and `uml/<name>.html`. The model format, with a complete example, is in [references/model.md](references/model.md).

To build a page from a model yourself, or with another theme, and to convert a sequence model:

```
python3 shared/scripts/artifact_page.py --type uml-communication-diagram --model checkout.communication.uml.json --theme alt --out checkout.html
python3 skills/uml-communication-diagram/scripts/from_sequence.py checkout.sequence.uml.json
```

## Requirements

`python3` (3.8 or later, standard library only). The page loads the layout library from a CDN when opened (and the fonts too, with a theme that uses Google Fonts; the default theme uses system fonts and loads none); offline it falls back to a simple grid layout that keeps each lifeline in its box, and says so. The conversion from a sequence model needs the sequence diagram skill of the same plugin (it validates the input with it).

<!-- performance:start -->
## Performance

Not measured. This skill is derived from [`uml-object-diagram`](../uml-object-diagram/README.md): it reuses that skill's renderer, layout and model conventions, whose measured performance is on its page. A person validated a sample page on 2026-12-01 (plugin 0.9.0). **Decision:** adopt (validated, not measured).
<!-- performance:end -->
