---
summary: UML sequence diagram from code, an API description, a trace or a scenario in prose, as one self-contained HTML page with the full interaction notation, a head strip that keeps participants in view, light/dark switch and replaceable themes
---

# uml-sequence-diagram

Draws a UML sequence diagram from source code, from an API or protocol description, from logs or traces, or from a scenario told in prose, and writes it as one self-contained HTML page that opens straight from disk. The skill writes a small JSON model of who calls whom and in which order; a script validates it, lays the diagram out on a fixed grid of columns and rows and assembles the page, so the look is the plugin's shared visual language, the same as the class diagram's, and never something the model improvises. Activation bars, replies and message numbers follow from the model, so they are always balanced and consistent.

## What it produces

- **A page** `<name>.html`, drawn in the plugin's shared visual language:
  - participants as header-band heads on dashed lifelines, people as actor figures; participants grouped in boxes (modules, bounded contexts, tiers) drawn as tinted, labelled zones, up to sixteen; a participant outside every box is neutral with a dashed outline;
  - numbered messages of every kind with their standard ends: synchronous (filled arrowhead) with its dashed reply, asynchronous (open arrowhead), create (dashed, to the new participant's head), destroy (a cross ending the lifeline), self messages as loops, found and lost messages with their dots, and gates on the frame of a reusable interaction;
  - activation bars, nested when a participant calls itself or is called back;
  - combined fragments `alt`, `opt`, `loop`, `par`, `break` and `critical` as frames with their operator tag, operands and guards, nested to any depth; a reusable interaction drawn once in its own `sd` frame and used elsewhere through a `ref` frame;
  - notes, with an optional stereotype for a rule the reader must see, and state invariants on a lifeline;
  - a head strip: once the participant heads scroll out of view, their copies stay at the top of the drawing, aligned with their lifelines through scrolling and zoom, for the interaction in view;
  - zoom (out, in, Fit, 1:1; Ctrl or Cmd with the wheel and a pinch zoom around the pointer, dragging the empty part pans);
  - a click on a participant pins it and its messages, a click on a message pins it with its sender and receiver, a click on a `ref` scrolls to the interaction it names (Esc, a second click or a click on empty space releases the pin); Tab reaches participants, then messages in drawing order, and Enter pins them;
  - **view options** in the page head: switches for replies (key `R`) and notes with state invariants (key `N`); message numbers stay the same when replies are hidden;
  - under the drawing, a legend of only what the page uses, a counts line (interactions, participants, messages per kind, fragments) and a messages table (number, from, message, to, kind) linked to the drawing by highlighting;
  - a Dark mode toggle that starts from your system preference and remembers your choice.
- **A model** `<name>.sequence.uml.json` beside it: plain data, the only file the skill writes by hand. It is what a later change edits, so the diagram can be revised without starting over.

By default both go to `./uml/` in the working folder; name a file or folder in the request to put them elsewhere.

## Inputs

| You give | The skill does |
|---|---|
| Source code (TypeScript, Java, C#, Python, ...) | one participant per object or service in the call chain, named by role and type; each call a synchronous message nesting the calls it makes, its return value as the reply; callbacks, events and publishes asynchronous; `new` a create message; branches `alt` or `opt`, loops `loop`, an early exit `break`, a transaction `critical`, concurrent tasks `par` |
| An API or protocol description | one participant per party; request and response as a synchronous message with its reply; notifications asynchronous; status-code branches as an `alt` |
| Logs or traces | messages ordered by timestamp and nested by span or correlation id; a call from outside the trace is a found message, one that is never answered a lost message, a repeated sequence a `loop` |
| A scenario in prose | actors from the people, participants from the systems and modules, the numbered steps in order; "if" and "otherwise" give `alt` or `opt`, "for each" gives `loop`, "at the same time" gives `par` |
| A change request ("add a retry loop around the payment call") | edits the existing model and builds the page again |

## Options

Ask for them in the request.

- **Replies and notes.** Chosen on the page itself, not in the request: the skill never drops a reply or a note for an audience.
- **Boxes.** Up to sixteen; they take the theme's five group colors in order and cycle from the sixth, and every box carries its label.
- **Theme.** `default` (system fonts, pale header bands), `alt` (solid bands, Google Fonts), or the path of your own theme file. Asked once per project and recorded in its instructions file (`AGENTS.md`, else `CLAUDE.md`); a theme named in a request applies to that page only. Every theme works in light and dark.
- **Location.** A file or folder for the output.

## Example

```
Draw the sequence diagram of one GET /orders/:id request through this code,
with the found and missing outcomes as alternatives:
<paste the controller, service and repository>
```

The skill writes `uml/<name>.sequence.uml.json` and `uml/<name>.html`: the client as an actor, the controller, service, repository and database on their lifelines, each call with its reply and its activation bar, and an `alt` frame with the two outcomes. The model format, with a complete example, is in [references/model.md](references/model.md).

To build a page from a model yourself, or with another theme:

```
python3 shared/scripts/artifact_page.py --type uml-sequence-diagram --model checkout.sequence.uml.json --theme alt --out checkout.html
```

## Requirements

`python3` (3.8 or later, standard library only). The page needs no network: its layout is computed in the page itself (a theme that uses Google Fonts loads its fonts when opened; the default theme uses system fonts and loads none).

<!-- performance:start -->
## Performance

With the plugin, the same prompts took 86.3% fewer tokens, 86.2% less time and 76.8% less cost than without it (medians of 3 runs per arm, summed over 3 cases).

| Case | Tokens (without → with) | Time (without → with) | Cost per run (without → with) |
|---|---:|---:|---:|
| easy | 119,965 → 94,555 (-21.2%) | 112.7 s → 28.3 s (-74.9%) | $0.44 → $0.22 (-50.5%) |
| medium | 426,412 → 134,237 (-68.5%) | 451.6 s → 53.4 s (-88.2%) | $1.38 → $0.32 (-76.5%) |
| complex | 2,914,776 → 245,658 (-91.6%) | 965.5 s → 128.8 s (-86.7%) | $3.39 → $0.67 (-80.3%) |
| **Total** | 3,461,153 → 474,450 (-86.3%) | 1529.8 s → 210.5 s (-86.2%) | $5.21 → $1.21 (-76.8%) |

Tokens count input, cache and output over every model of the session; time is wall-clock; cost is in USD. Each case shows the median of its runs; the total adds the medians of the cases.

- **Evaluated:** 2026-11-30, plugin 0.6.0, model claude-opus-5-5, effort medium, 3 runs per arm.
- **Result:** meets target; goal: at least 20.0% fewer tokens and 20.0% less time. **Decision:** adopt (2026-11-30).
<!-- performance:end -->
