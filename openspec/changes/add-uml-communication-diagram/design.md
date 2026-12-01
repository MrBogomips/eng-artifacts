# Design

## Context

The graph UML types share `shared/uml/uml-layout.js` (elkjs layout with zones as compound nodes, CENTER edge labels reserved with their size, `U.placeLabels`, the grid fallbacks, self loops) and `shared/uml/uml-notation.js` (end shapes, `U.drawConnector`, the header-band node with an underlined title, `U.actorFigure`, legend samples). The object diagram's renderer (`skills/uml-object-diagram/assets/uml-object-diagram.js`, 246 lines) is the template: build the drawing model `p` (nodes, rels, zones), size the nodes, `U.layoutElk` or `U.layoutGrid`, place labels, hops, draw, register the highlight, the cards. The sequence diagram owns the interaction model (`references/model.md`: participants, boxes, a step tree of messages with nested `steps` and `reply`, fragments) and draws the message ends with existing primitives: `A.edgePath(..., {head: true})` for the filled head, `U.endShape(..., 'arrow')` for the open arrowhead, `dashed` for a reply. The in-flight use case diagram draws an actor as a node of the graph with type-local `measureFigure`, `drawFigure` and the figure's outline profile in `depthAt` (its connectors end on the figure, not on the bounding box). The highlight registry (`A.hl`) flags, for a link, its `els`, its two nodes and its table rows; it has no notion of a path. See proposal.md for why the type is derived.

## Goals / Non-Goals

**Goals:**
- A thin `uml-communication-diagram` renderer on the shared layout and notation, of the object diagram's size.
- A deterministic conversion from a sequence model, so drawing an existing sequence diagram costs no modelling.
- One actor node for the use case and the communication diagram.
- Every other type renders exactly as before.

**Non-Goals:**
- No change to `uml-layout.js`, `core.js`, `chrome.js`, `page.css`, `artifact_page.py` or the themes; no new token; no new layout engine.
- No reading of a `.sequence.uml.json` by the page or the assembler: conversion is a separate, explicit step.

## Decisions

### D1. Model

`<name>.communication.uml.json`: `title`, optional `description`, optional `boxes` (`id`, `label`; at most 16), `lifelines` (`name` unique, optional `kind` `lifeline`|`actor`, `type`, `box`, `stereotypes`; at least two), optional `links` (`from`, `to`; an unordered pair, declared at most once; a self link allowed), `messages` (at least one step). A step is a message `{ "message", "kind": "sync"|"async", "from", "to", "guard"?, "iteration"?, "reply"?, "steps"? }` or a concurrent step `{ "concurrent": [ <message>, <message>, ... ] }` (2 to 26 branches, each one message, which may nest). `reply` is a label or `true`, on `sync` only; at most one of `guard` and `iteration` (`iteration` may be an empty string, drawn `*`). Nested `steps` are what is sent while the message is handled; the sender of a nested message is not constrained, so a valid sequence model always converts. The participant fields copy the sequence diagram's so the two models read alike. The validator (`validate(model) -> list[str]`, CLI as the other types) follows the sequence diagram's: unknown fields, `x`, `y`, `position`, `style`, `number` rejected with the element named; duplicate names; unknown box or lifeline; the kind, reply, guard and iteration rules; the concurrent branch count; duplicate link pairs.

- *Alternative: reuse the sequence model unchanged (participants, interactions, fragments) and read it directly.* Rejected: fragments, notes, `ref`, gates, found and lost have no drawing here, so the validator would accept a model the page cannot show; guards and iterations written as fragments are heavier to author for this diagram's only use of them.
- *Alternative: explicit numbers in the model.* Rejected: numbers derived from order and nesting cannot drift from the structure (issue: "numbering derives from message order and nesting"), and the sequence model already rejects them.

### D2. Numbering

The renderer numbers the tree in model order: top-level messages `1`, `2`, …; nested under `n`, `n.1`, `n.2`; a concurrent step at position `k` of its list (counted like a message) gives branch letters `ka`, `kb`, …, and the branch message's nested steps `ka.1`. A reply is a drawn message with its call's number. The validator computes the same numbers only to name messages in its errors (`message 1.2a "charge(total)"`).

### D3. Conversion from a sequence model: a script

`skills/uml-communication-diagram/scripts/from_sequence.py <in>.sequence.uml.json [--interaction <name>] [--out <file>] [--force]`. It validates the input with the sequence diagram's own validator (imported from `../../uml-sequence-diagram/scripts/`; on errors it prints them and writes nothing), converts one interaction (default: the first), validates the result with the communication validator and writes `<name>.communication.uml.json` next to the input unless `--out` says otherwise; it refuses to overwrite without `--force`. Mapping: participants → lifelines (same fields); boxes → boxes; message → message (`create` → `async`, label kept); fragment operands, recursively: `loop` → `iteration` = guard (or `""`), `opt`, `alt`, `break`, `critical` → `guard` = guard, set on the operand's top-level messages, the innermost fragment winning; `par` → one concurrent step whose branches are the operands' top-level messages (an operand with several gives several branches). Dropped and reported, one line each with its path in the sequence model (`Get order > steps[0] > steps[1]: note`): notes, states, `ref` steps, destroy, gates on `fromGate`/`toGate` messages, found and lost messages (their nested steps are kept, raised one level), a guard displaced by an inner one, a `par` operand's order, the other interactions. Participants that no kept message names are kept as lifelines (they stay in the sequence diagram's columns too). Exit 0 when written, 1 on errors.

- *Alternative: a documented skill step in which the agent rewrites the model by hand.* Rejected: it costs tokens on every use and can drift from the rules; a script is deterministic and testable.
- *Alternative: conversion in the page script (the assembler accepting `--type uml-communication-diagram --model x.sequence.uml.json`).* Rejected: the assembler validates one model format per type, the dropped elements would be invisible to the user, and a follow-up edit needs a communication model file anyway.

### D4. Lifeline nodes and the shared actor node

A `lifeline` is the object diagram's node built the same way: `title` `name : Type`, or `name` alone without a type (a name is required), `titleUnderline: true`, stereotype chips, no rows; `U.sizeNode` and `U.drawNode`. An `actor` is the use case diagram's actor node. Its type-local `measureFigure`, `drawFigure` and the figure branch of `depthAt` move to `shared/uml/uml-notation.js` as `U.sizeActorNode(n, nameClass)`, `U.drawActorNode(layer, n, nameClass)` and `U.actorDepth(c, side, t)` (the figure's outline across a side at `t`), verbatim; the use case renderer calls them in place of its own. Each type keeps its own end fitting: the communication renderer, after layout and before labels, extends or shortens the last segment of each route ending at an actor to `U.actorDepth`, after moving the end into the figure's span as the use case diagram does (an end on the top lands on the head, on a side within the figure's height).

- *Alternative: a second copy in the communication renderer.* Rejected: two copies of one notation shape drift (VC-3), the reason the stick figure itself was shared.
- *Alternative: move the use case diagram's whole end fitting (`fitEnds`, spreading, label clearing) to the shared layout.* Rejected for now: it carries use-case-only rules (merged generalization triangles, ellipse ends); the communication diagram needs only the figure's profile. A third consumer moves it, with the serialized-drawing diff.
- *Alternative: actor ends on the bounding box.* Rejected: a visible gap between line and figure, as the use case diagram already decided.

### D5. Links

Links are the union of the declared ones and the pairs of every message's sender and receiver (unordered; `from` = the first lifeline of the pair in model order, so routes are stable). A rel of the drawing model per link, drawn by `U.drawConnector` as `{shape: none/none, dashed: false}`, with hops; a self link is the object diagram's loop (`U.loopPoints`, `padR` reserved). Each rel carries its messages, split into groups by direction and drawn kind (`sync`, `async`, `reply`), groups ordered by their first message's number.

### D6. The message block: reserved as the link's centre label

The messages of a link are drawn in one block, handed to the layout as the rel's CENTER label (`labels.center = {w, h, ...}`), so ELK and the grid's `U.placeLabels` reserve and place it beside the link's middle like any centre label. Block content per group: an arrow row (3u long, u high) then the group's labels, one per line (line height of the edge label face), label `<number>[ <[guard]|*[iteration]>]: <message>` with the number, guard and iteration in `.t-data` and the message in `.edge-label`; a reply `<number>: <label>` or `<number>` alone. Block size: width = max(3u, widest label) + 1.5u (room for a vertical arrow beside the text), height = sum of group heights. After placement the renderer finds the route segment nearest the block centre: on a horizontal segment the arrow is drawn horizontal along the block's edge nearest the line, labels on the far side; on a vertical segment the arrow is drawn vertical, the labels beside it. The arrow points from sender to receiver along the route's direction. Ends: `sync` `A.edgePath(pts, {head: true})`; `async` `A.edgePath` plus `U.endShape(..., 'arrow')`; `reply` dashed plus the open arrowhead: the sequence diagram's ends, so no `page.css` class is added. Level `numbers` (D7) shrinks labels to the number only; level `links` gives no centre label at all.

- *Alternative: one arrow per message, each with its own label.* Rejected: a link with five messages gets five arrows fighting for the middle; UML's own notation groups a direction's messages next to one arrow.
- *Alternative: arrows drawn by a new shared primitive.* Rejected: only this type draws them; the parts are existing primitives.

### D7. View options

Detail levels `all` / `numbers` / `links` (keys `1`, `2`, `3`) registered with `A.viewOptions`, and a `Replies` switch (key `r`, shown only when the model has a reply), as the sequence diagram's; each redraws through `A.redraw` and lays out again (the block sizes change).

### D8. Highlight of a lifeline and of a message path

Through the registry unchanged. Each link is registered with `A.hl.link(linkId, a, b, {els: [line, its arrows, its labels]})`, so pinning a lifeline (`A.hl.node`) flags its links, their messages and the lifelines at the other ends. Each message is also registered as `A.hl.link('m' + number, from, to, {els})` with `els` its call path: its own label and arrow, the labels and arrows of its ancestors and descendants, their links' lines and the nodes of every lifeline on the path; its row in the messages table links to it. A label is focusable (`focusable` in `A.hl.link`) so the path is reachable by keyboard. Pinning a lifeline also flags the message entries that touch it, so their paths light up: the lifeline's part in the whole interaction, an accepted reading.

### D9. Cards

Messages table `Messages`: No. (data face), From, Message, To, Kind (a pill, dashed for async and reply), Guard or iteration, Reply; rows in number order (`1`, `1.1`, `1.1.1`, `1.2a`, `1.2b`, `2`: numeric parts compared as numbers, letters in order). Legend: Lifelines (instance title sample, the actor sample when used), Links, Messages (one arrow sample with a numbered label per kind used, the guard and the iteration label when used), Stereotypes, Boxes (swatches, outside every box). Counts line: `n lifelines · n links · n boxes · n messages (n sync, n async, n replies)`.

### D10. Checked against drawings made before the move

Before moving the actor node, the builder produces the page of every valid fixture of `erd`, `uml-class-diagram`, `uml-object-diagram`, `uml-package-diagram`, `uml-sequence-diagram` and `uml-use-case-diagram` with the `default` and `alt` themes into `_agents_workspace/add-uml-communication-diagram/baseline/` and records, in headless Google Chrome, the serialized SVG of each drawing in light and dark. After the move it repeats and diffs: every diff must be empty.

### D11. Visual contract

`references/design.md`, "Notation shapes are fixed", UML bullet gains **Communication (communication diagram)**: a lifeline is the instance node (title underlined, chips, no rows), an actor the shared actor node; a link is the object diagram's link with no name and no mark, a loop for a self link, with hops; messages are drawn beside the link's middle as short arrows parallel to it (3u long), one per direction and kind, pointing to the receiver, with the sequence diagram's ends (filled head sync, open arrowhead async, dashed with the open arrowhead reply); beside each arrow its labels stacked in number order, the number, guard in brackets and iteration `*[...]` in the data face, the message in the edge label face; a box is the zone. The coherence map gains a "UML communication" column: header-band node (lifeline), plain node (actor figure), group color, zone, chip, highlight (lifeline: it, its links, their messages, the lifelines at the other ends; message: its call path), details table (messages: number, from, message, to, kind, guard or iteration, reply), data face (message numbers, guards, iterations, lifeline types), connector (link: solid, no mark, with hops; messages as arrows beside it).

### D12. Sample and skill text

Two sample files under `evals/uml-communication-diagram/sample/`: `checkout.communication.uml.json` (the proposal's sample case, every shape of the Derivation table) and `checkout.sequence.uml.json`, the same interaction as a sequence model with a `loop`, an `opt` and a `par` fragment, from which `from_sequence.py` produces a model equal to the first except where its report says. `SKILL.md`: triggers on communication diagram, collaboration diagram, who talks to whom, drawing an existing sequence diagram as a communication diagram, and changes to a diagram it produced; runs `shared/scripts/project_theme.py get` and follows `shared/references/theme-choice.md` as every artifact skill; with a sequence model as the source runs `from_sequence.py` and relays its report; otherwise writes only `<name>.communication.uml.json`, reading `references/model.md` once; runs the assembler. Plugin 0.9.0 in both manifests.

### Token roles

No token role is added or changed. Consumed by the new type: `--node`, `--band`, `--band-ink`, `--ink`, `--ink-2`, `--line`, `--surface`, `--group-1`…`--group-5`, `--neutral`, `--accent`, `--key-stereotype`, `--mark`, `--zone-mix`, `--chip-mix`, `--highlight-mix`, `--stroke-mix`, `--radius`, `--zone-radius`, `--stroke`, `--arrowhead`, the body and data faces. The use case diagram consumes the same roles as before.

## Risks / Trade-offs

- [The block placed beside a short or bent link reads as belonging to another link] → the block is the link's own centre label, so ELK keeps it next to its edge; `U.placeLabels` keeps labels off nodes and other labels; the sample review checks it, and a fix round may split a link's two directions to its two sides.
- [A vertical segment with a wide block pushes lifelines far apart] → the build does not wrap labels, so a long message widens its block; level `numbers` gives a compact drawing. Label wrapping and the remaining grid-fallback placement findings are tracked in issue #35.
- [Path highlight through `els` flags many elements on a deep tree] → paths are short in practice; no registry change.
- [Moving the actor node changes the use case diagram] → D10's diff on every fixture in both themes and modes; the change does not pass with a difference. The use case change is not archived yet: if its validation asks for a fix to the actor node, that fix is made in the shared function and both diffs are re-run.
- [The conversion drops what the user cares about (a `ref`, a note)] → every dropped element is reported with its path, and the skill relays the report.

## Migration Plan

No user-facing migration: existing models and commands are unchanged. Rollback is reverting the change.
