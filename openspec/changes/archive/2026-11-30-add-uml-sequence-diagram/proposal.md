# Proposal

## Why

The plugin draws structure (ERD, UML class, object and package diagrams) but no behavior. A sequence diagram is the first behavioral type (issue #21, wave W4 of #14). It is also the anchor of the interaction family: the communication (#25), timing (#27) and interaction overview (#26) diagrams reuse its interaction model. Developers and architects draw call flows from code, API and protocol descriptions, logs and traces, or a scenario in prose. Unassisted, an agent spends 2.6 to 9.6 M tokens and 27 to 31 minutes on one complex page (5.6 to 7.4 USD at effort `xhigh`), and three attempts give three different looks, label sizes and interaction sets.

## What Changes

- **UML sequence diagram artifact.** A new plugin skill, `uml-sequence-diagram`, an anchor (full path: no anchor of its own, a new layout engine and new notation shapes). It turns a call flow in code, an API or protocol description, a log or trace, or a scenario in prose into a small JSON model, validates it and produces the page:
  - **Model content:** participants (lifelines and actors, with a type and stereotypes) grouped in boxes; one or more interactions; in each, a tree of steps: messages of every kind (synchronous with an optional reply, asynchronous, create, destroy, self, found, lost), combined fragments with operands and guards (`alt`, `opt`, `loop`, `par`, `break`, `critical`), interaction uses (`ref`) with gates, notes and state invariants. A synchronous message holds the steps the receiver performs before replying, so activations are balanced by construction.
  - **Drawing:** a deterministic layout of columns and rows, no layout library and no external script. Participant heads are the design's header-band nodes, boxes are zones in group colors, activation bars take the node role in the participant's group color, messages are connectors in the line role with UML ends. Messages are numbered. Every interaction is drawn in its own `sd` frame, and a `ref` is linked to the frame it names.
  - **Page:** the participant heads of the interaction in view stay visible at the top while the page scrolls. Click highlighting of a participant (its lifeline, its messages, the participants at their other ends), of a message (it and its two participants) and of a `ref` (it and the frame it names, scrolled into view). Messages are reachable by keyboard. Two view switches redraw the drawing: replies (`R`) and notes (`N`). A messages table, a legend and a counts line.
- **Shared page.** Two additions, opt-in per artifact type, the existing types unchanged:
  - **Head strip:** a strip at the top of the drawing frame that keeps a type's head row visible while the page scrolls vertically, following the frame's horizontal scroll and the zoom.
  - **Keyboard reach of connectors:** a type may make its connectors reachable with Tab and pinned with Enter or Space, as nodes already are.
- **Design extension (the person's decision, with this proposal).** In `.claude/skills/visual-contract/references/design.md`, the UML line of "Notation shapes are fixed" gains the sequence notation, each shape drawn with existing roles; no token role is added:
  - lifeline (a dashed vertical line in the line role), actor (a stick figure in the outline role), activation bar (a narrow node in the participant's group color, nested bars offset to the right);
  - message ends: synchronous with the connector's filled head; asynchronous with the open arrowhead; reply as the dashed variant with the open arrowhead; create as the dashed variant with the open arrowhead ending on the head it creates; destroy as an X of two notation strokes ending the lifeline; self message as a loop on the activation; found message from a filled dot, lost message into a filled dot;
  - combined fragment: a frame in the line role, its operator in a pentagon tag in the data face, operands split by a dashed separator, guards in brackets in the data face and the secondary ink; the `sd` frame and the `ref` frame are the same frame (a `ref` filled with the node role, covering the lifelines it spans, its name centered); a gate is where a message meets a frame, with its name beside it;
  - note: a node body with a folded corner, an optional stereotype chip; state invariant: a rounded box on the lifeline in the node role;
  - a "UML sequence" column in the coherence map.
- **Version.** The plugin goes to 0.6.0.

## Capabilities

### New Capabilities

- `uml-sequence-diagram-artifact`: UML sequence diagrams. Covers the model the skill writes, its validation, the sources it starts from, the notation, interactions and references, the layout, the head strip, highlighting, view switches, the messages table, the legend and the counts line.

### Modified Capabilities

- `artifact-page`: two opt-in requirements are added, the head strip and the keyboard reach of connectors.

## Exploration

- **Issue:** [MrBogomips/eng-artifacts#21](https://github.com/MrBogomips/eng-artifacts/issues/21).
  - The brief: the issue's body, confirmed by the person (notation in scope; sources: code of a call flow, an API or protocol description, logs or traces, a scenario in prose).
  - The record: the issue's exploration comment.
- **Prompt:** one complex prompt, `_agents_workspace/explore-uml-sequence-diagram/cases/complex/prompt.md` (fingerprint `6d75fd51c7e7`), in Italian and anonymized from the person's use case.
  - A payment-demand flow across the modules of a modular monolith: participants grouped by module, rules on the allowed call directions, the outbox pattern (a notice written in the producer's transaction, delivered later), a reusable delivery interaction referenced with a gate, a signature that may be refused, receipts arriving in parallel, a delivery that may fail.
  - It asks for the full notation, numbering, module boxes, notes, click highlighting, a legend and a light/dark switch.
- **Runs:** three unassisted runs at effort `xhigh`, all delivered and skill-free (sketch `sketch-2026-11-30T11-55-22Z`, 19.65 USD).
- **Chosen run:** run 3, `evals/results/sketch-2026-11-30T11-55-22Z/sketch-complex/with-3/deliverables/sequence-diagram.html`. No further hints.

Features kept, and the role each one maps to:

| Feature (run 3) | Role in the vocabulary |
|---|---|
| Participant head: name, type, stereotype | header-band node (reused): name in the band, the type in one data-face row, stereotype chips in `--key-stereotype` (reused) |
| Actor figure with its name | notation shape (new), drawn with `.node-outline` in the group color; name in the node label face (reused) |
| Module boxes; external systems outside every box | zone and `--group-1` … `--group-5` (reused); a participant outside every box `--neutral` with a dashed outline (reused) |
| Lifeline | notation shape (new): `--line`, the boundary dash |
| Activation bars, nested | `.node` formula in the participant's group color (reused), notation geometry (new) |
| Synchronous, asynchronous, reply, create, destroy, self, found, lost messages | connector, `.edge-head`, dashed variant, `.notation` (reused); X, loop and dots (new shapes, existing roles) |
| Message numbers and labels | edge label (reused); the number in the data face (reused) |
| Combined fragments with operands and guards; `sd` and `ref` frames; gates | frame (new shape) in `--line`, tag text in the data face, guards in `--ink-2` (reused roles) |
| Notes, and rule notes in a style of their own | note (new shape) in the node role; a rule note carries a stereotype chip (reused) in place of a style of its own |
| State invariants | state box (new shape) in the node role |
| Click a participant or a message: highlight, the rest dimmed | highlight, `--mark`, `--dim` (reused); pinned by click (reused) |
| Messages reachable by keyboard | focus ring (reused) on connectors, opt-in in the shared page (new behavior) |
| Participant heads kept visible while scrolling | head strip (new shared primitive), drawn with the heads' own roles |
| Drag to pan, Ctrl/Cmd+wheel zoom, keyboard zoom | zoom (reused, already shared) |
| Details panel of the selection | details table (reused): a messages table, its rows highlighted with the selection |
| Legend; light/dark from the system preference, remembered | legend card, Dark mode toggle (reused) |
| Checks of unique numbering and balanced activations | the validator and the model's tree structure (no role) |

Deliberately left out:
- **The model checks shown on the page** (run 3's numbering and activation checks, the architecture-rules check all three runs computed from the prompt's allowed directions). The validator and the tree model make the first two hold by construction; allowed call directions are domain rules, which a note can state.
- **The list of steps beside the diagram.** The messages table carries the numbers in order.
- **Run 2's jump buttons, run 1's print stylesheet and per-pair dependency table.** A pinned `ref` scrolls to its frame; printing and dependency analysis are outside the type.
- **The fragment operators outside the brief** (`neg`, `strict`, `seq`, `ignore`, `consider`, `assert`), continuations and general orderings.
- **Opening at 80% and Fit as a starting state.** The page starts at drawn size, where no text is under 10.5px; Fit stays a button.
- **Run 3's palette, fonts and sizes.** None carries into the plugin.

## Visual contract

| Invariant | How this change keeps it |
|---|---|
| VC-1 one style source | The sequence renderer, its layout file and the shared additions hold no color, font family or size of their own. Sizes derive from `--arrowhead`, `--stroke` and the shared primitives' metrics; the new shapes are classes in `page.css` written with existing tokens. The style-source test covers the new files. |
| VC-2 semantic tokens | Only role-vocabulary names are used and no token role is added: every new shape maps to an existing role (line, node, group, zone, chip, edge label, mark). |
| VC-3 same role, same look | A participant head is the shared header-band node, a box the shared zone, a stereotype the shared chip; messages use the shared connector, head and notation ends; highlight, legend, details table, counts line, zoom and toggle are the shared ones. The coherence map gains the sequence column, and the reviewer compares a sequence page with a class diagram page side by side. |
| VC-4 themable | Both shipped themes and a project theme copy produce the sequence page with no other edit, since no token is added. |
| VC-5 light and dark | Every new shape uses roles that already have light and dark values in both themes. The reviewer renders the sequence page and the class diagram in both themes and both modes. |
| VC-6 the switch | The sequence page carries the shared Dark mode toggle and its `T` shortcut; the two view switches are the shared switch, told apart in every theme and mode by the toggle's roles and focus ring. The head strip follows the mode with the rest of the page. |

## Effectiveness

- **Testbed:** `evals/uml-sequence-diagram/`, seeded from the exploration.
  - **Complex:** the sketch prompt, revised by the fair-case rules: the payment-demand flow with every notation feature, module boxes, a referenced interaction with a gate, highlighting, legend, light/dark.
  - **Medium:** a subset of the brief from a scenario in prose: a deadline notice raised by a scheduled job (a found message), written to an outbox and delivered asynchronously to a notification centre, read by an operator and resolved by the originating module; module boxes, `alt` and `opt`, notes.
  - **Easy:** a subset from source code: a short call chain (controller, service, repository, database) with synchronous calls and replies and one `alt` for a missing record.
  - Each case names a self-contained HTML deliverable, `sequence-diagram.html`, and never names the plugin; names are neutral.
- **Graders:** mechanical only: the deliverable exists, one regex per expected participant name, the skill was used (plugin arm only).
- **Arms:** with the plugin and without it, the same prompts, model `claude-opus-5-5` at effort `medium`, three runs each.
- **Targets:** the defaults. Summed over the cases' medians: at least 20% fewer tokens and at least 20% less time, no case worse on either measure, and every plugin run passing its checks.
- **Cost:** measured and reported, not capped.
- **Baseline first:** the testbed runs once with `--baseline` before the skill is built, to record the baseline and check that every case is fair. The sketches are not the baseline.
- **Decision:** the user reviews the kept deliverables of both arms and records `adopt`, `rework` or `reject` in `evals/uml-sequence-diagram/RESULTS.md`.

## Impact

- **New:** `skills/uml-sequence-diagram/`, containing:
  - `SKILL.md` and `README.md`;
  - `references/model.md`;
  - `scripts/uml_sequence_diagram_model.py`;
  - `assets/uml-sequence-diagram.js`, `uml-sequence-diagram-layout.js` and `uml-sequence-diagram.json` (no external script; the shared UML scripts);
  - test fixtures under `tests/fixtures/uml-sequence-diagram/` and the testbed under `evals/uml-sequence-diagram/`.
- **Changed in the plugin:**
  - `shared/page/core.js`: keyboard reach of connectors, opt-in;
  - `shared/page/chrome.js` and `page.css`: the head strip, opt-in; the classes of the new notation shapes;
  - the manifests (0.6.0);
  - the README skills table;
  - the structural tests (style source, assembler, a model test for the new type).
- **Existing types:** ERD and the class, object and package diagrams draw exactly as before; their tests must still pass unchanged.
- **Harness:** `visual-contract/references/design.md` (the sequence notation, the coherence-map column); `AGENTS.md` (state, change history).
- **Out of scope:**
  - the communication, timing and interaction overview diagrams, which derive from this one later;
  - moving the interaction model or layout into `shared/uml/` (done by the first derived type that needs it, as the class diagram's notation was);
  - the fragment operators left out above, search and export;
  - outputs other than the HTML page;
  - the relationship with the `plantuml` plugin.
