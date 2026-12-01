# Design

## Context

The UML types share `shared/uml/uml-layout.js` (1079 lines: geometry from `--arrowhead`, the elkjs layout with zones as compound nodes nested to any depth, `fitEnd` which brings connector ends onto a node's rectangle clear of its corners, label placement, the grid fallbacks `layoutGrid` and `layoutGridNested`) and `shared/uml/uml-notation.js` (258 lines: end shapes, `drawConnector`, end and centre labels, the header-band node, the folder node, legend samples). A derived type is a thin renderer that builds the drawing model `p` (nodes, rels, zones), measures its nodes, calls `U.layoutElk` or a grid, then draws (see `skills/uml-package-diagram/assets/uml-package-diagram.js`, 245 lines). The actor stick figure is a private function of `skills/uml-sequence-diagram/assets/uml-sequence-diagram.js` (`actorFigure`, 3u tall, head u across, `.node-outline` strokes). The layout knows only rectangles: every connector end lands on a node's bounding box. See proposal.md for why the type is derived.

## Goals / Non-Goals

**Goals:**
- A thin `uml-use-case-diagram` renderer (a few hundred lines) on the shared layout and notation.
- One actor figure for the sequence and the use case diagram.
- Every other type renders exactly as before.

**Non-Goals:**
- No change to `uml-layout.js` (ellipse ends are fitted by the type, D3), to `artifact_page.py`, to the themes or to `page.css` beyond what D6 names.
- No new token, no new layout engine, no actors inside subjects, no nested subjects.

## Decisions

### D1. Model

`<name>.usecase.uml.json`: `title`, optional `description`, `actors` (`id`, `name`, optional `notation` `figure`|`box`, `abstract`, `stereotypes`), `useCases` (`id`, `name`, optional `subject`, `abstract`, `stereotypes`, `extensionPoints`: list of names), optional `subjects` (`id`, `name`), `relationships` (`kind`, `from`, `to`; an association optional `fromMultiplicity`, `toMultiplicity`; an extend optional `condition`, `extensionPoint`; any optional `label`). Ids are one namespace across actors and use cases, so a relationship names its ends without a type prefix. Direction: association from the actor to the use case (the validator accepts either order and the renderer normalises it, so actors lay out on the first layers), include from the including to the included use case, extend from the extending to the extended use case, generalization from the child to the parent. Multiplicities use the class diagram's grammar (`1`, `0..1`, `*`, `1..*`, `n..m`). The validator (`validate(model) -> list[str]`) follows the class diagram's: unknown fields, positions and styles rejected with the element named, duplicate ids, unknown references, the kind and end-type rules of the spec, include and generalization cycles, sixteen subjects at most.

- *Alternative: separate id spaces with typed references (`actor:x`).* Rejected: heavier to write by hand and by the skill, and no diagram needs an actor and a use case with the same id.

### D2. The use case node: an ellipse sized around its content

The renderer measures the content block: the stereotype chips line (when any), the name (wrapped at 24u into at most three lines, node label face), and, at detail level 1, a `.node-rule`, the heading `extension points` and one row per point in the data face, rows of the header metrics' row height. The ellipse circumscribes the block with its axes √2 times the block's half sizes plus an inset of u/2, so every corner of the text block lies inside the outline; the width is at least 10u and the height at least 4u. The node box handed to the layout is the ellipse's bounding box. It is drawn as an `ellipse` with the `.node` fill and the `.node-outline` stroke in the subject's group (`ungrouped` dashed outside every subject, accent when there are no subjects), the rule as a chord clipped to the ellipse's width at its height.

- *Alternative: the classifier rectangle with an ellipse icon (UML's other use case notation).* Rejected for the default: the ellipse is what readers recognise; left out of the scope.
- *Alternative: a header band inside the ellipse.* Rejected: a band does not fit the shape, and the notation fixes the ellipse with the name centred.

### D3. Connector ends meet the ellipse (type-local post-processing)

After the layout (ELK or grid), and before labels are placed, the renderer fits each end at a use case: an end on the top or bottom side is first moved, with its adjacent bend, into the middle half of the side (`moveAlong`-style, keeping the route orthogonal), an end on the left or right side into the middle half of the height; then the end is extended along its last segment to the ellipse outline (for a vertical last segment at x: `y = cy ∓ b·√(1 − ((x − cx)/a)²)`, and the same for horizontal). The end mark is drawn at the new end by `U.drawConnector` unchanged. This keeps `uml-layout.js` untouched, so no other type can change.

- *Alternative: teach `fitEnd` and `attachPoints` an `ellipse` flag in the shared layout.* Rejected for now: it touches the code every UML type runs through, for one consumer; if a later type (a state diagram's initial or final node, an activity's decision) needs non-rectangular ends, the fitting moves to the shared layout in that change, with the serialized-drawing diff.
- *Alternative: let ends stop at the bounding box.* Rejected: a visible gap between line and outline breaks the notation (spec: "Connector meets the ellipse").

### D4. The actor figure moves to the shared notation

`actorFigure(g, cx, y, u, ungrouped)` moves verbatim from the sequence renderer to `uml-notation.js` as `U.actorFigure`, with a sample helper `U.actorSample()` for legends; the sequence renderer calls them in place of its own. The figure's metrics (3u tall) are exposed as `U.ACTOR_HEIGHT = 3` (in units of u). In the use case diagram an actor with the `figure` notation is a node of the graph whose box is `max(name width, 3u) + u` wide and `3u + u/2 + row` high, the figure centred at the top and the name under it in `.t-label`; an actor with the `box` notation is `U.sizeNode` / `U.drawNode` with the chips `«actor»` plus its stereotypes and no rows. The serialized drawing of every sequence fixture must be identical before and after (D7).

- *Alternative: a second copy in the use case renderer.* Rejected: two copies of one notation shape drift, against VC-3.

### D5. Groups, subjects and actors

A subject is a zone of the drawing model (`p.zones`, one level, label = subject name), group roles in order of first appearance, cycling from the sixth, exactly as class diagram packages. Use cases take their subject's group; outside every subject when subjects exist, neutral with the dashed outline; no subjects defined, accent. Actors are never in a zone and are drawn in the **neutral role with a solid outline**: standing outside the subject is what an actor is, so the dashed "outside every group" marking would mislabel every actor. This is a drawing rule of the new column, not a new role. The grid fallback is `U.layoutGrid` (zones one level), as the class diagram.

### D6. Relationships and labels

Each relationship becomes a rel of the drawing model drawn by `U.drawConnector`: association `{shape: none/none, dashed: false}` with the multiplicities as end labels (`U.endLabel`); include and extend `{to: 'arrow', dashed: true}` with the centre label `«include»` or `«extend»` (plus ` [condition]` at detail level 1 and 2), as the package diagram's keyword dependency; generalization `{to: 'triangle', dashed: false}`. No `page.css` class is added: the ellipse uses `.node` and `.node-outline`, the compartment `.node-rule`, `.t-label` and `.t-data`; the visual contract's design.md gains the notation and the column (D9).

- *Alternative: the extend condition as a note attached by a dashed line (UML's own form).* Rejected: a note is a new node of the graph with its own layout cost and the sequence diagram's note is type-local; the label is shorter to read and the details table carries the condition and the extension point in full.

### D7. Checked against drawings made before the move

Before moving the actor figure, the builder produces the page of every valid fixture of `erd`, `uml-class-diagram`, `uml-object-diagram`, `uml-package-diagram` and `uml-sequence-diagram` with the `default` and `alt` themes into `_agents_workspace/add-uml-use-case-diagram/baseline/` and records, in headless Google Chrome, the serialized SVG of each drawing in light and dark. After the move it repeats and diffs: every diff must be empty. No screenshot per fixture (lean validation).

### D8. View options, highlight, cards

Detail levels `all` / `no-points` / `names` (keys `1`, `2`, `3`; D-level 3 hides extension points, multiplicities and conditions, keeps keywords), registered with `A.viewOptions` and redrawn through `A.redraw`. Highlight with `A.hl.node` for actors and use cases and `A.hl.link` for relationships, the table rows linked. Details table `Relationships`: From, Kind (a pill, dashed for include and extend), To, Details (multiplicities in words, condition, extension point). Legend sections Actors (figure, box when used), Use cases (ellipse, with extension points when any are drawn), Subjects (a zone swatch), Relationships (one sample per kind used), Stereotypes (chips used). Counts line: `n actors · n use cases · n subjects · n relationships (n associations, n includes, n extends, n generalizations)`.

### D9. Visual contract

`references/design.md`, "Notation shapes are fixed", UML bullet gains **Use cases**: the ellipse (node body role, group outline, name centred in the node label face, italic when abstract, chips above it), the extension-point compartment (a node rule chord, the heading and rows in the data face), the actor as a graph node (the sequence diagram's figure, or the header-band node with the «actor» chip, neutral with a solid outline, never inside a subject), the subject as the zone, the association without marks with multiplicities at the ends, include and extend as the keyword dependency, the extend's condition in brackets after the keyword, generalization with the triangle; ends meet the ellipse outline. The coherence map gains a "UML use case" column filling the rows: header-band node (an actor in box notation), plain node (the use case ellipse; the actor figure), group color, zone, chip, highlight, details table, data face, connector.

### D10. Sample and skill text

The sample `evals/uml-use-case-diagram/sample/shop.usecase.uml.json` follows the proposal's sample case and covers every shape of the Derivation table. `SKILL.md` triggers on use case diagram, actors and what they can do, functional requirements or user stories to draw, and changes to a diagram it produced; it says how to model by source (a role becomes an actor, a goal a use case, "always uses" an include, "optionally, when" an extend with its condition, a "kind of" a generalization, a system or module a subject), writes only `<name>.usecase.uml.json`, reads `references/model.md` once, and runs the assembler. Plugin version 0.7.0 in both manifests.

### Token roles

No token role is added or changed. Consumed by the new type: `--node`, `--ink`, `--ink-2`, `--band-ink`, `--line`, `--group-1`…`--group-5`, `--neutral`, `--accent`, `--key-stereotype`, `--mark`, `--zone-mix`, `--chip-mix`, `--highlight-mix`, `--stroke-mix`, `--radius`, `--zone-radius`, `--stroke`, `--arrowhead`, the body and data faces. The sequence diagram consumes the same roles as before.

## Risks / Trade-offs

- [ELK places actors among the use cases rather than at the sides] → associations are directed actor to use case so actors take the first layers; if the sample review finds actors inside a subject's span, a fix round adds an optional per-node `layoutOptions` passthrough to `elkNode` in `uml-layout.js` (today it passes only id and size) and sets ELK's first-layer constraint on actor nodes, with D7's diff repeated on every type; failing that, the skill goes back to the spec process (`skill-derivation`, "Back to the full path").
- [An orthogonal end near the bounding box's corner extends far to reach the ellipse] → D3 first moves ends into the middle half of a side, where the ellipse is at least 0.87 of its half-axis deep.
- [Long use case names make wide, tall ellipses] → wrapping at 24u into at most three lines, the rest elided with the full name in the details table and the highlight label.
- [Moving the actor figure changes the sequence diagram] → D7's serialized diff on every sequence fixture in both themes and modes; the change does not pass with a difference.

## Migration Plan

No user-facing migration: existing models and commands are unchanged. Rollback is reverting the change.
