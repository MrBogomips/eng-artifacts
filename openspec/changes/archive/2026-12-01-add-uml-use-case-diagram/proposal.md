# Proposal

## Why

The plugin draws four structural UML types and the sequence diagram, but nothing that answers the first question of a requirements phase: who uses the system and for what. The use case diagram is a graph of nodes and orthogonal connectors in subject boundaries, the shape the class diagram's engine already lays out, so it can be delivered as a derived skill (issue #23, wave W6 of #14) at the cost of a build and a sample validation, with the shared UML notation of `shared/uml/` and the actor figure the sequence diagram already draws.

## What Changes

- New artifact skill `uml-use-case-diagram` (issue #23): a model of actors, use cases (with optional extension points), subjects (system boundaries) and the relationships between them (associations with optional multiplicities, `«include»`, `«extend»` with an optional condition and extension point, generalization of actors and of use cases), drawn as a self-contained page. Model file `<name>.usecase.uml.json`.
- The actor stick figure moves from the sequence diagram's renderer into `shared/uml/uml-notation.js`, so both types draw one figure; the sequence diagram renders exactly as before.
- The visual contract gains the use case notation (the use-case ellipse with its extension-point compartment, the subject boundary, the actor as a node of the graph, the `«include»` and `«extend»` dependencies) and a "UML use case" column in its coherence map; the person approves them with this proposal. No token is added.
- Plugin version 0.6.0 to 0.7.0; `AGENTS.md` updated (state, layout, commands, model naming, change history); the README skills table by `kpi.py doc`.

## Derivation

The skill is **derived** (`skill-derivation`): no exploration, no performance evaluation, gated by the person's validation of one sample page.

- **Issue:** #23.
- **Anchor:** `uml-class-diagram`, adopted (`evals/uml-class-diagram/RESULTS.md`, 2026-11-18).
- **Reused:** the page shell and chrome; elkjs 0.11.1 through `shared/uml/uml-layout.js` with zones as compound nodes and the grid fallback with its notice; the connectors, end shapes, edge labels, end labels and line hops of `shared/uml/uml-notation.js`; the hollow triangle of generalization; the package diagram's keyword dependency (dashed line, open arrowhead at the supplier, keyword in guillemets at the middle); the header-band node with the stereotype chip (the box form of an actor); zones in the group roles (up to sixteen, five colors cycling) and the neutral dashed outline of an element outside every zone; the detail-level view option, the details table, the legend card, the counts line, the pinned highlight; the model conventions (data only, unknown fields rejected, positions rejected).
- **Added notation**, each shape mapped to a role of the visual contract's vocabulary:

  | Shape | Role | Status |
  |---|---|---|
  | Use case: an ellipse holding its name, centred, in the node label face (italic when abstract) | node body role, outline in its subject's group color (the node formula); the ellipse is fixed by the notation | reused roles, **new notation shape** |
  | Extension-point compartment: below the name inside the ellipse, a `.node-rule`, the heading `extension points` and one row per point in the data face | node rule, data face in `--ink-2` | reused roles, part of the new shape |
  | Actor as a stick figure with its name under it | the sequence diagram's actor figure (`.node-outline` strokes, node label face), now a node of the graph | reused shape, moved to the shared notation |
  | Actor as a classifier box: header-band node with the «actor» chip | header-band node, `--key-stereotype` chip | reused |
  | Subject (system boundary): a rectangle around its use cases with its name at the top left | the zone, its label the subject name | reused roles, new reading of the zone |
  | Association actor to use case: a solid line, no end mark, optional multiplicities at the ends | line role, end labels in the data face | reused |
  | `«include»` and `«extend»`: the package diagram's keyword dependency; an extend carries its condition in brackets after the keyword | line role, dashed, `.notation` open arrowhead, edge label | reused shape, new keywords |
  | Generalization of actors and of use cases: solid line, hollow triangle at the parent | line role, `.notation-ring` | reused |

  No role is missing: the ellipse is the one new shape and is added to the visual contract with this approval.
- **Sample case:** an online shop with two subjects, `Shop front` and `Back office`: actors `Customer`, `Registered customer` (a specialization of `Customer`), `Warehouse clerk` and `Payment service` (drawn as an «actor» box, a system actor); about ten use cases among them `Browse catalogue`, `Place order` (extension point `payment`), `Pay` with the specializations `Pay by card` and `Pay by voucher`, `Log in` included by `Place order` and `Track order`, `Apply discount` extending `Place order` under the condition `[voucher entered]` at `payment`, `Ship order` and `Restock item` in the back office; multiplicities on one association; one abstract use case; one use case outside every subject. Model `evals/uml-use-case-diagram/sample/shop.usecase.uml.json`.
- **Left out:** nested subjects and subjects with stereotypes (a subject is one level, its name is its label), the extend condition as a separate note (it is the connector's label), associations between two use cases or two actors, navigability on associations, use cases owned by a classifier drawn as a class box, the rectangle notation of a use case (classifier with an ellipse icon), actors drawn inside a subject.

## Capabilities

### New Capabilities
- `uml-use-case-diagram-artifact`: the use case diagram skill, its model, its validation and its page.

### Modified Capabilities
None. The actor figure's move to the shared notation changes where code lives, not what the sequence diagram does; its spec stays as it is.

## Visual contract

- **VC-1 (one style source):** the ellipse, the compartment and the actor take every value from theme tokens through `page.css` classes and the shared primitives; the renderer and the moved actor figure hold no color, font or size literal (sizes derive from `--arrowhead` and the header metrics), checked by `tests/validate-style-source.sh`.
- **VC-2 (semantic tokens):** only role names of the vocabulary are used; no token is added or renamed.
- **VC-3 (same role, same look):** an actor is the sequence diagram's figure, the «actor» box is the class diagram's header-band node, a subject is the class diagram's zone, the connectors are the class and package diagrams' lines, ends and labels, with hops. The coherence map gains a "UML use case" column.
- **VC-4 (themable):** `default.css` and `alt.css` are unchanged; the page renders under any complete theme, including a project theme.
- **VC-5 (light and dark):** text sits on grounds the design already checks (node body, zone, band, highlight); the ellipse outline is a group outline on the surface or a zone ground, pairs already in the contrast list. The page is checked in light and dark under the default and the alternate theme.
- **VC-6 (the switch):** the page uses the shared Dark mode toggle unchanged.

The sequence diagram must draw exactly as before the actor figure moves, and the other types are untouched: the build compares their serialized drawings before and after.

## Impact

- Shipped: new `skills/uml-use-case-diagram/` (SKILL.md, README.md, references/model.md, validator, renderer, `assets/uml-use-case-diagram.json` pinning elkjs 0.11.1 and listing the shared UML scripts); `shared/uml/uml-notation.js` (the actor figure); `skills/uml-sequence-diagram/assets/uml-sequence-diagram.js` (calls the shared figure); manifests to 0.7.0; `README.md` skills table (by `kpi.py doc`).
- Harness: `.claude/skills/visual-contract/references/design.md` (notation shapes, coherence map), `AGENTS.md`.
- Tests and evals: fixtures and a model test for the new type, assembler cases, the sample model and its validation entry in `evals/uml-use-case-diagram/RESULTS.md`.
- No new dependency: elkjs 0.11.1 is the one already pinned.
