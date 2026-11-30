# Proposal

## Why

The sequence diagram shows an interaction along a time axis; it does not show who is linked to whom, and a reader who wants the structure of a collaboration (which objects talk, over which links, in which nesting) has to reconstruct it. The communication diagram draws the same interaction as a graph of instance boxes and links with numbered messages along them. It reuses the object diagram's drawing and the sequence diagram's interaction model, so it can be delivered as a derived skill (issue #25, wave W8 of #14) at the cost of a build and a sample validation.

## What Changes

- New artifact skill `uml-communication-diagram` (issue #25): a model of lifelines (instances or actors), links (declared, or implied by the messages exchanged) and an ordered tree of messages (sync, async, with an optional reply, a guard or an iteration, nested calls and concurrent branches), drawn as a self-contained page in which every message is numbered from its order and nesting (`1`, `1.1`, `2a`). Model file `<name>.communication.uml.json`.
- A conversion script turns an existing sequence diagram model (`<name>.sequence.uml.json`) into a communication diagram model, so the skill can draw an existing sequence diagram as a communication diagram; what has no counterpart (notes, states, `ref` frames, gates, destroy, found and lost messages) is dropped and reported.
- The actor drawn as a node of the graph (the shared stick figure with its name under it, its size and where a connector meets it) moves from the use case diagram's renderer into `shared/uml/uml-notation.js`, so both graph types draw one actor node; the use case diagram, and every other type, renders exactly as before.
- The visual contract gains the communication notation (the message arrow drawn alongside a link, the stacked message labels with their sequence numbers, guard and iteration marks) and a "UML communication" column in its coherence map; the person approves them with this proposal. No token is added.
- Plugin version 0.8.1 to 0.9.0; `AGENTS.md` updated (state, layout, commands, model naming, change history); the README skills table by `kpi.py doc`.

## Derivation

The skill is **derived** (`skill-derivation`): no exploration, no performance evaluation, gated by the person's validation of one sample page.

- **Issue:** #25.
- **Anchor:** `uml-object-diagram`, adopted (`evals/uml-object-diagram/RESULTS.md`, validated 2026-11-19): its renderer structure, layout engine (elkjs 0.11.1 through `shared/uml/uml-layout.js`), model conventions and visual vocabulary. The interaction model and the message ends come from `uml-sequence-diagram`, adopted (`evals/uml-sequence-diagram/RESULTS.md`, 2026-11-30); both are already in the visual contract, so no new layout engine and no new vocabulary are needed.
- **Reused:** the page shell and chrome; elkjs through `U.layoutElk` with boxes as compound nodes, the grid fallback with its notice; the object diagram's instance node (the header-band node with the title `name : Type` underlined, stereotype chips) and its link (a solid line, a self link as a loop, line hops); the sequence diagram's participant vocabulary (`lifeline` or `actor`, type, box, stereotypes), its message kinds and their ends (filled head for sync, open arrowhead for async, dashed with an open arrowhead for a reply), its numbering in the data face, its box zones (up to sixteen, five group colors cycling, neutral dashed outline outside every box, accent with no boxes); the actor stick figure (`U.actorFigure`) and the use case diagram's actor node; the view options, details table, legend card, counts line and pinned highlight; the model conventions (data only, unknown fields rejected, positions and numbers rejected).
- **Added notation**, each shape mapped to a role of the visual contract's vocabulary:

  | Shape | Role | Status |
  |---|---|---|
  | Lifeline: an instance box titled `name : Type` (or the name alone), underlined, no rows | the object diagram's header-band node | reused |
  | Actor lifeline: the stick figure with its name under it, a node of the graph | the shared actor node (use case diagram) | reused, moved to the shared notation |
  | Link: a solid line between two lifelines, a loop for a self link, no mark and no name (its middle carries the messages) | line role, the object diagram's link | reused |
  | Message arrow: a short arrow drawn parallel to its link, beside it, pointing from sender to receiver; filled head (sync), open arrowhead (async), dashed with an open arrowhead (reply) | line role, connector head role, `.notation` | reused roles and ends, **new notation shape** (the arrow alongside a link) |
  | Message label: `1.2 [guard]: place(order)` or `1.3 *[each item]: reserve(item)`, the sequence number, guard and iteration in the data face, the message in the edge label face, several labels stacked by the arrow in number order | data face, edge label | reused roles, **new notation shape** (the stacked numbered labels) |
  | Box: a zone around its lifelines | the zone, group roles | reused |

  No role is missing: the two new shapes are added to the visual contract with this approval.
- **Sample case:** an order checkout: lifelines `customer` (actor), `web : CheckoutPage`, `orders : OrderService`, `cart : Cart`, `stock : Inventory`, `payments : PaymentGateway` and `mail : Mailer`, in two boxes `Front` and `Core` with the gateway and the mailer outside both; about twelve messages: `1: checkout()` from the customer, nested calls down to `1.1.2` with a reply, a guarded `[cart not empty]` message, an iteration `*[each line]: reserve(item)`, a concurrent pair `1.2a: charge(total)` and `1.2b: notify(order)` (async), a self message on `orders`, one declared link that carries no message and the others implied. Model `evals/uml-communication-diagram/sample/checkout.communication.uml.json`; the same interaction also as a sequence model in the sample folder, converted by the script, to show the conversion.
- **Left out:** messages not along a link (found and lost messages, gates), sequence-only elements (notes, state invariants, `ref` frames, destroy, create as its own kind: the converter keeps a create as an async message), more than one interaction per diagram, multi-object lifelines, link names and navigability marks (the link's middle carries the messages), a guard and an iteration on the same message, sequential messages inside one concurrent branch (a branch holds one message, which may nest).

## Capabilities

### New Capabilities
- `uml-communication-diagram-artifact`: the communication diagram skill, its model, its validation, the conversion from a sequence model and its page.

### Modified Capabilities
None. The actor node's move to the shared notation changes where code lives, not what the use case diagram does; its spec (in the in-flight change `add-uml-use-case-diagram`) stays as it is.

## Visual contract

- **VC-1 (one style source):** the message arrows, the labels, the lifelines and the actor node take every value from theme tokens through `page.css` classes and the shared primitives; the renderer and the moved actor node hold no color, font or size literal (sizes derive from `--arrowhead` and the header metrics), checked by `tests/validate-style-source.sh`.
- **VC-2 (semantic tokens):** only role names of the vocabulary are used; no token is added or renamed.
- **VC-3 (same role, same look):** a lifeline is the object diagram's instance node, an actor the use case diagram's actor node, a link the object diagram's link, the message ends and numbering the sequence diagram's, a box the sequence diagram's zone. The coherence map gains a "UML communication" column.
- **VC-4 (themable):** `default.css` and `alt.css` are unchanged; the page renders under any complete theme, including a project theme.
- **VC-5 (light and dark):** text sits on grounds the design already checks (node body, band, zone, the edge label halo on the surface, highlight); arrows use the line role. The page is checked in light and dark under the default and the alternate theme.
- **VC-6 (the switch):** the page uses the shared Dark mode toggle unchanged.

The use case diagram must draw exactly as before the actor node moves, and the other types are untouched: the build compares their serialized drawings before and after.

## Impact

- Shipped: new `skills/uml-communication-diagram/` (SKILL.md with the theme step, README.md, references/model.md, the validator `scripts/uml_communication_diagram_model.py`, the converter `scripts/from_sequence.py`, the renderer `assets/uml-communication-diagram.js`, `assets/uml-communication-diagram.json` pinning elkjs 0.11.1 and listing the shared UML scripts); `shared/uml/uml-notation.js` (the actor node); `skills/uml-use-case-diagram/assets/uml-use-case-diagram.js` (calls the shared actor node); manifests to 0.9.0; `README.md` skills table (by `kpi.py doc`).
- Harness: `.claude/skills/visual-contract/references/design.md` (notation shapes, coherence map), `AGENTS.md`.
- Tests and evals: fixtures and a model test for the new type, converter tests, assembler cases, the sample models and their validation entry in `evals/uml-communication-diagram/RESULTS.md`.
- No new dependency: elkjs 0.11.1 is the one already pinned.
