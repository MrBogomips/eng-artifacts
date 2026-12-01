---
summary: UML use case diagram of actors, use cases and system boundaries with include, extend and generalization, drawn like the class diagram
---

# uml-use-case-diagram

Draws a UML use case diagram from user stories, functional requirements, a functional specification or a list of actors and features, and writes it as one self-contained HTML page that opens straight from disk. The skill writes a small JSON model; a script validates it, lays the diagram out and assembles the page, so the look is the plugin's shared visual language, the same as the class and sequence diagrams', and never something the model improvises.

## What it produces

- **A page** `<name>.html`, drawn in the plugin's shared visual language:
  - use cases as ellipses: the name centred (italic when abstract), the stereotype chips above it, and, under a rule, the extension points where another use case may extend it;
  - actors outside every system boundary, as the sequence diagram's stick figure with the name under it, or as a box with the «actor» chip for a system that calls in;
  - subjects (system boundaries) as labelled areas in the group colors, in order of first appearance, up to sixteen, the five colors cycling from the sixth; a use case outside every subject is drawn neutral with a dashed outline;
  - associations as plain lines with optional multiplicities at the ends, «include» and «extend» as dashed connectors with an open arrowhead (an extend shows its condition in brackets), and generalization of actors and of use cases as a hollow triangle at the parent; connectors meet the ellipse outline;
  - automatic layout, connectors that hop over the ones they cross, and zoom (out, in, Fit, 1:1; Ctrl or Cmd with the wheel and a pinch zoom around the pointer, dragging the empty part pans);
  - **view options** in the page head: the level of detail (all details, no extension points, names only; keys `1`, `2`, `3`); changing it draws the diagram again for the new sizes;
  - a click on an actor, a use case or a connector pins its highlight (Esc, a second click or a click on empty space releases it), Tab reaches an actor or a use case and Enter pins it;
  - under the drawing, a legend of only what the page uses, a counts line (actors, use cases, subjects, relationships per kind) and a relationships table (from, kind, to, details) linked to the drawing by highlighting;
  - a Dark mode toggle that starts from your system preference and remembers your choice.
- **A model** `<name>.usecase.uml.json` beside it: plain data, the only file the skill writes by hand. It is what a later change edits, so the diagram can be revised without starting over.

By default both go to `./uml/` in the working folder; name a file or folder in the request to put them elsewhere.

## Inputs

| You give | The skill does |
|---|---|
| User stories ("as a customer I want to track my order") | one actor per role, one use case per goal, an association from the actor to each of its use cases |
| Functional requirements or a functional specification | one subject per system or module, its functions as use cases inside it, the users and calling systems as actors outside, an include for a function that always uses another, an extend for an optional or conditional behaviour |
| A list of actors and features | the actors, one use case per feature, an association per "who does what" |
| A change request ("add a use case Export report for the clerk") | edits the existing model and builds the page again |

## Options

Ask for them in the request.

- **Level of detail.** Chosen on the page itself, not in the request: the skill never trims extension points, multiplicities or conditions for an audience.
- **Theme.** `default` (system fonts, pale header bands), `alt` (solid bands, Google Fonts), or the path of your own theme file. Asked once per project and recorded in its instructions file (`AGENTS.md`, else `CLAUDE.md`); a theme named in a request applies to that page only. Every theme works in light and dark.
- **Location.** A file or folder for the output.

## Example

```
Draw the use case diagram of this specification: customers browse the catalogue and place orders,
which always requires logging in; a voucher is optional at payment. The warehouse clerk ships orders.
<paste the rest>
```

The skill writes `uml/<name>.usecase.uml.json` and `uml/<name>.html`. The model format, with a complete example, is in [references/model.md](references/model.md).

To build a page from a model yourself, or with another theme:

```
python3 shared/scripts/artifact_page.py --type uml-use-case-diagram --model shop.usecase.uml.json --theme alt --out shop.html
```

## Requirements

`python3` (3.8 or later, standard library only). The page loads the layout library from a CDN when opened (and the fonts too, with a theme that uses Google Fonts; the default theme uses system fonts and loads none); offline it falls back to a simple grid layout that keeps each use case in its subject, and says so.

<!-- performance:start -->
## Performance

Not measured. This skill is derived from [`uml-class-diagram`](../uml-class-diagram/README.md): it reuses that skill's renderer, layout and model conventions, whose measured performance is on its page. A person validated a sample page on 2026-12-01 (plugin 0.7.0). **Decision:** adopt (validated, not measured).
<!-- performance:end -->
