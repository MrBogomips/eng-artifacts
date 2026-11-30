# Design

## Context

The motivation is in `proposal.md`; the behavior is in the two spec deltas. This design builds on the plugin as it stands at 0.5.0:

- **Assembly.** `shared/scripts/artifact_page.py` inlines the theme, `page.css`, `core.js`, `chrome.js`, the type's external scripts, the type's shared scripts (the `"shared"` list of `assets/<type>.json`), the type's `<type>-*.js` helpers, `<type>.js`, then the model as JSON. It loads the validator from `scripts/<type with - as _>_model.py`.
- **Shared primitives.** `core.js`: header-band node (band 34, rows 24, optional band chips and rules), zone, chip, connector path with hops, edge labels, the highlight registry `A.hl` with pinning and keyboard reach of nodes. `chrome.js`: Dark mode toggle, zoom with pan and Ctrl/pinch, shortcuts, `A.viewOptions` and `A.redraw`, the legend and details cards, the counts line.
- **Shared UML scripts.** `shared/uml/uml-layout.js` (elkjs graph layout, the geometry `U.G` derived from the theme) and `shared/uml/uml-notation.js` (connector ends, labels, header-band and folder nodes, legend samples). `uml-notation.js` reads the geometry `uml-layout.js` derives, so a type that uses it lists both.
- **Design rules.** `design.md` fixes the UML structural notation; it has nothing for interactions. The page starts at drawn size, and no text is under 10.5px at that size.

## Goals / Non-Goals

**Goals:**
- A sequence page that run 3 of the exploration would recognise as its own in functionality, drawn entirely with the shared roles.
- A layout that is deterministic and needs no library: the same model gives the same drawing, offline.
- A model in which activations, numbering and fragment nesting cannot be inconsistent, so the validator checks references and the structure does the rest.
- Every existing type renders exactly as before.

**Non-Goals:**
- Moving the interaction model or layout into `shared/uml/`. The first derived type that needs it (communication or timing) moves it, as `add-uml-object-and-package-diagrams` moved the class diagram's notation.
- Persisting the view switches across visits or in the URL.
- Continuations, general orderings, coregions, duration and time constraints (the timing diagram's territory), lifelines with selectors or decomposition.

## Decisions

### D1. Type name and files

The type is `uml-sequence-diagram`, the skill's folder name:

| File | Purpose |
|---|---|
| `skills/uml-sequence-diagram/SKILL.md` | the skill |
| `skills/uml-sequence-diagram/README.md` | capabilities and performance |
| `references/model.md` | the model format, the modelling rules by source, one complete example |
| `scripts/uml_sequence_diagram_model.py` | `validate(model) -> list[str]` |
| `assets/uml-sequence-diagram-layout.js` | columns, rows, activations, frames, label wrapping |
| `assets/uml-sequence-diagram.js` | renderer, head strip registration, highlight, view switches, legend, table, counts |
| `assets/uml-sequence-diagram.json` | `{"scripts": [], "shared": ["uml/uml-layout.js", "uml/uml-notation.js"]}` |

Model files are named `<name>.sequence.uml.json`. `uml-layout.js` is listed only because `uml-notation.js` reads its geometry; no ELK call is made and no external script is loaded, so the page has no "layout unavailable" notice.

*Alternative:* list only `uml-notation.js` and refactor it to derive its geometry itself. Rejected: it changes a shared file the three adopted UML types depend on, for no gain to them.

### D2. The model

```json
{
  "title": "Intimazione di pagamento",
  "description": "optional",
  "boxes": [{ "id": "finanza", "label": "Concessioni.Finanza" }],
  "participants": [
    { "name": "Operatore", "kind": "actor" },
    { "name": "Finanza", "kind": "lifeline", "type": "FinanzaContracts", "box": "finanza",
      "stereotypes": ["module"] }
  ],
  "interactions": [
    {
      "name": "Intimazione",
      "gates": [],
      "steps": [
        { "message": "termine scaduto", "kind": "async", "found": true, "to": "Finanza",
          "steps": [
            { "message": "generaAtto(modello)", "kind": "sync", "from": "Finanza", "to": "Documenti",
              "steps": [
                { "message": "crea", "kind": "create", "from": "Documenti", "to": "Documento" }
              ],
              "reply": "id documento" },
            { "fragment": "critical", "operands": [{ "guard": "stessa transazione", "steps": [ … ] }] }
          ] },
        { "fragment": "alt", "operands": [
            { "guard": "firmato", "steps": [ … ] },
            { "guard": "rifiuto", "steps": [ { "destroy": "RichiestaFirma", "by": "Documenti" } ] } ] },
        { "ref": "Consegna avviso", "over": ["Outbox", "Notifiche", "Piattaforma"],
          "in": [{ "gate": "avviso", "from": "Outbox", "message": "avviso", "kind": "async" }] },
        { "note": "Pronta non spedisce", "over": ["Comunicazioni"], "stereotype": "regola" },
        { "state": "Pronta per l'invio", "on": "Comunicazioni" }
      ]
    },
    { "name": "Consegna avviso", "gates": ["avviso"],
      "steps": [ { "message": "avviso", "kind": "async", "fromGate": "avviso", "to": "Notifiche" } ] }
  ]
}
```

- **Steps** are a tree. A `sync` or `async` message holds in `steps` what its receiver does while it handles it; a `sync` message's `reply` (a label, or `true` for an unlabelled one) is drawn from the receiver back to the sender after those steps. A fragment's operands hold steps. So an activation is the span of a message's own steps, and it is balanced by construction.
- **Self message:** `from` equals `to`; its steps nest a second activation on the same lifeline.
- **Found and lost:** `found: true` with no `from`; `lost: true` with no `to`.
- **Create:** `kind: "create"`; the receiver's head is drawn at that row. **Destroy:** a step `{ "destroy": <participant>, "by": <optional sender> }`; with `by`, a message labelled «destroy» goes from the sender to the X.
- **Gates:** an interaction declares its formal `gates`; inside it a message uses `fromGate` or `toGate`. A `ref` passes actual gates in `in` and `out`. A `ref` to an interaction not in the model is external: its gates are not checked.
- **Participants in an interaction** are those its steps name, in model order; a `ref`'s `over` adds the participants it covers.

*Alternative:* a flat list of messages with explicit `activate` and `deactivate` (PlantUML's form). Rejected: it lets activations and replies go unbalanced, which run 3 had to check after drawing; the tree makes the check unnecessary and is what the skill already reasons with when it reads code or a trace.

### D3. Validation

`validate(model)` returns every problem, each naming the element by its path (`interactions[0].steps[3].operands[1]`) and the field:

- names: participants, boxes and interactions unique; at most sixteen boxes; a participant's box exists;
- messages: a kind among `sync`, `async`, `create`; `from` and `to` participants of the model (or a gate of the enclosing interaction), unless `found` or `lost`; not both missing; `reply` only on `sync`; `steps` not on `create`;
- fragments: an operator among `alt`, `opt`, `loop`, `par`, `break`, `critical`; one operand exactly for `opt`, `loop`, `break`, `critical`; at least one for `alt` and `par`; no empty operand;
- creation and destruction: a created participant appears in no earlier step of its interaction; no step names a participant after its destroy;
- references: a `ref` names an interaction of the model or is marked `external`; its gates exist in the referenced interaction; a `ref` covers at least one participant; no interaction references itself, directly or through others;
- notes and states: a note has one placement (`leftOf`, `rightOf` or `over`) on existing participants; a state is `on` an existing participant;
- markup: no `x`, `y`, `position`, `style` or `number` field anywhere; no HTML in labels.

### D4. Layout

`uml-sequence-diagram-layout.js` computes every position from the model, the text measurements (`A.textWidth`) and the geometry unit u = `--arrowhead`; it holds no literal style value. Each interaction is laid out on its own and the frames are stacked, the main one first, separated by 2u.

- **Columns.** Participants in model order, kept contiguous per box (a box's participants move up to the first of them, stable otherwise). A head is the header-band node at its minimum width for its name, chips and type row. The gap between two adjacent lifelines is the largest of: half of each head plus 2u; for every message between them, its label width plus 2u; and for a message spanning several gaps, its label width shared over the gaps it spans, the deficit added to the narrowest gap first. Self loops, notes beside a lifeline and nested activation offsets widen the gap to their right.
- **Labels.** A label wider than 32u wraps on word boundaries, and its row grows by a line. The number (data face) precedes the label.
- **Rows.** A cursor runs down the step tree. A message takes one row (its label block over the line, then u); a self message two; a note or a state its own height; a fragment adds its tag row on entry, a guard row per operand, a separator between operands and u on exit; a `ref` its frame height; a created participant's head the height of a head.
- **Activations.** A message with steps opens a bar on its receiver at its row and closes it after its last step (after the reply row for `sync`). A bar nested on an active lifeline is offset u/2 to the right. Messages start and end at the edge of the sender's and receiver's innermost open bar.
- **Fragments.** A frame spans horizontally the lifelines its steps name plus the `over` of its notes and `ref`s, padded by 1.5u; a nested frame is inset by u per level inside its parent; vertically from its tag row to its exit gap.
- **Frames.** The `sd` frame wraps the heads, the lifelines and every step, with its tag in the top-left corner; gates sit on its left edge (`fromGate`) or right edge (`toGate`), named in the data face. A found message starts from a dot on the frame's left edge and a lost message ends on a dot on its right edge, like a gate with no name; their lines cross the lifelines in between without hops (decided by the person after the evaluation: a dot placed a fixed distance from the receiver landed beside another lifeline and read as a broken message from it).
- **Boxes.** A zone per box per interaction, spanning its participants' columns, from above the heads to the end of the lifelines, with the zone primitive's label room.

The same model therefore always gives the same drawing, and a test compares two serializations.

*Alternatives:* ELK `layered` with fixed ports (rejected: a sequence diagram's geometry is a grid with a time axis, which a graph layout neither needs nor keeps stable); a fixed column width (rejected: long labels then overflow, as in run 1, or the diagram grows wide for nothing).

### D5. Notation shapes

The new shapes are classes in `page.css`, written with existing tokens only, and drawn by the renderer:

| Shape | Class and roles |
|---|---|
| Participant head | `A.headerNode` (reused): name in the band, chips via `bandChips`, the type in one data-face row; group color from its box |
| Actor | `.node-outline` strokes (group color), head circle u across, figure 3u tall; the name below in the node label face |
| Lifeline | `.lifeline`: `--line`, `--stroke`, the boundary dash pattern |
| Activation bar | `.node` (reused formula) in the participant's group color, u wide |
| Synchronous message | `.edge` with `.edge-head` (reused) |
| Asynchronous message | `.edge` with the open arrowhead `U.endShape(…, 'arrow')` in `.notation` (reused) |
| Reply, create | `.edge.dashed` with the open arrowhead (reused) |
| Destroy | `.notation` X, two strokes 1.6u long, ending the lifeline |
| Self message | `.edge` loop 2u right of the bar, one row down, with its kind's end |
| Found, lost | a filled dot of radius 0.4u in `.edge-head` at the open end, on the `sd` frame's left (found) or right (lost) edge |
| Fragment, `sd`, `ref` frame | `.frame`: no fill (`ref`: `--node`), `--line`, `--stroke`; tag `.frame-tag`: a pentagon on `--surface` with a `--line` outline, text `.t-frame` in the data face, 600, `--ink` |
| Operand separator, guard | `.frame-sep`: `--line`, the dashed variant's pattern; guard `[…]` in the data face, `--ink-2` |
| Gate | no symbol: the message ends on the frame; the gate name in the data face, `--ink-2`, beside the edge |
| Note | `.note`: the node body role, `--line` outline, a folded top-right corner of u; text in the body face; a stereotype chip in `--key-stereotype` |
| State invariant | `.state-box`: the node body role, `--line` outline, corners of half its height, centered on the lifeline |

A message crosses lifelines without hopping: lifelines are not connectors, and messages never cross each other because each has its own row, so `A.hops` is not called.

### D6. Head strip (shared)

`chrome.js` gains `A.headStrip(spec)`: a type passes, per interaction, the vertical span of the frame and a function that draws its head row into a given SVG group. The chrome keeps one strip element positioned over the drawing frame, under the sticky page head. On page scroll it shows the head row of the frame under the frame's top edge once that frame's own heads have left the view, and hides when none has; it copies the frame's horizontal scroll and the zoom transform; it is redrawn on `A.redraw`. The strip has the frame's `--surface` ground and a `--grid` rule under it.

*Alternative:* CSS `position: sticky` on a head row. Rejected: the drawing frame scrolls sideways (`overflow-x: auto`), which makes it the sticky container, so vertical stickiness relative to the page does not work; and the heads are SVG inside the drawing.

### D7. Keyboard reach of connectors (shared)

`A.hl.link` gains an option `focusable`: the connector group gets `tabindex="0"`, a `.focus-ring` path that follows the connector's bounds, and the same Enter and Space pinning as a node. Connectors join the focus order after the nodes, in registration order. Without the option nothing changes, so ERD and the class, object and package diagrams keep their focus order.

### D8. Highlight registration

- A participant is a node (`A.hl.node`) per interaction; its node group holds its head, lifeline, bars and, when it is the strip's, the strip head.
- A message is a link from its sender to its receiver (a self message links the participant to itself; a found or lost message has one end); its table row is the link's row. Messages are registered `focusable`.
- A `ref` is a link from the `ref` frame to the referenced interaction's `sd` frame node; pinning it also scrolls that frame into view.

### D9. View switches

`A.viewOptions` registers two switches, both on by default: `replies` (key `R`) and `notes` (key `N`). Hiding replies removes their rows but keeps every activation's extent (its close moves to the last remaining step's row plus u) and keeps the numbers of the remaining messages. Hiding notes removes notes and state invariants. Both redraw the drawing, the table, the legend and the counts line, keep the zoom and clear a pin.

### D10. Table, legend, counts

- **Messages table** (`A.details`): columns interaction, number, from, message, to, kind, fragment (the operator path with guards, e.g. `alt [rifiuto] › loop [per destinatario]`). A found or lost message shows `(found)` or `(lost)` for the missing end; a gate shows its name.
- **Legend** (`A.legend`): only what the drawing uses: message kinds, actor, activation, create, destroy, found, lost, each operator, `ref`, gate, note, state, each stereotype, each box with its zone sample.
- **Counts line:** interactions, participants, messages per kind, fragments.

### D11. Token roles added or changed

None. Every new shape uses existing roles:

| Token | Change | Consumers in this type |
|---|---|---|
| `--line`, `--stroke`, `--arrowhead` | none | lifelines, messages, frames, separators, X, dots |
| `--node`, `--fill-mix`, `--stroke-mix`, `--band-mix`, `--band-ink` | none | heads, bars, notes, state boxes, `ref` frames |
| `--group-1` … `--group-5`, `--neutral`, `--accent`, `--zone-mix` | none | boxes and the participants in them |
| `--key-stereotype`, `--chip-mix` | none | participant and note stereotypes |
| `--surface`, `--grid` | none | frame tags, the head strip |
| `--ink`, `--ink-2`, `--font-body`, `--font-data` | none | labels, numbers, guards, gate names, tags |
| `--mark`, `--dim`, `--highlight-mix` | none | highlight and focus |

Changes to `design.md`, for the person's approval with this proposal:
- **Notation shapes are fixed, UML:** a paragraph on the interaction notation as in D5 (shapes and their roles, sizes in u).
- **Coherence map:** a "UML sequence" column: header-band node = participant head (name in the band, type in one row); plain node = activation bar; group color = box, neutral dashed outside every box, accent with none; zone = box; chip = stereotype of a participant or a note; highlight = participant with its messages and the participants at their other ends, message with its two participants, `ref` with the frame it names; details table = messages (number, from, message, to, kind, fragment); data face = numbers, guards, frame tags, gate names, types; connector = messages, horizontal, with UML ends, no hops.
- **Geometry:** one line saying that lifelines are not connectors, so a message crossing a lifeline does not hop.

### D12. Skill behaviour

`SKILL.md` follows the UML class skill's steps: check `python3`; choose the output (`./uml/<name>.html` and `<name>.sequence.uml.json`); read `references/model.md` once; write only the model; run the assembler; report; edit the model on follow-ups. Modelling rules by source:

- **Code:** one participant per object or service taking part, named by its role (`orderService : OrderService` gives name and type); each call a `sync` message nesting the calls it makes, the return value as its reply; callbacks, events and queue publishes `async`; `new` of a participant a `create`; branches `alt`/`opt`, loops `loop`, early returns and thrown errors that end the flow `break`, transactions and locks `critical`, concurrent tasks `par`.
- **API or protocol description:** one participant per party; request and response as `sync` with reply, notifications as `async`; status-code branches as `alt`.
- **Logs or traces:** order by timestamp, nest by span or correlation id; a call whose caller is outside the trace is found; a message whose receiver never answers and is out of scope is lost; repeated identical sequences become a `loop`.
- **Prose:** actors from the people, participants from the systems and modules; numbered steps in order; "if", "otherwise", "when" give `alt`/`opt`; "for each", "until" give `loop`; "at the same time" gives `par`; a sub-flow told once and reused becomes its own interaction with a `ref`; constraints the reader must see become notes.
- **Boxes:** modules, bounded contexts, tiers or organisations the source names, at most sixteen.

### D13. Testbed

The testbed is seeded from the exploration as `skill-eval` prescribes: tag `uml-sequence-diagram`, `runs: 3`, `Skill` back in `allowed_tools`, deliverable `sequence-diagram.html` in each case, `timeout_seconds: 3600` for the complex case.

| Case | Prompt in outline | Graders |
|---|---|---|
| `uml-sequence-diagram-easy` | A short TypeScript call chain: `OrderController.get` calls `OrderService.find`, which calls `OrderRepository.byId`, which queries `Database`; a missing order returns 404. Asks for the sequence diagram of one request as a self-contained page with a light/dark switch. | `file_exists`; regex per participant (`OrderController`, `OrderService`, `OrderRepository`, `Database`); `tool_used: Skill` (with-only) |
| `uml-sequence-diagram-medium` | In Italian, a deadline notice in prose: a scheduled job (found message) finds a deadline at its threshold, the deadline module writes a notice to the outbox in its transaction, the outbox delivers it asynchronously to the notification centre, which checks the recipients against the user directory (`alt` duplicate key, `opt` unknown recipient); the operator reads the notice and updates the deadline; the module writes the resolution; module boxes, notes, numbering, click highlight, legend, switch. | `file_exists`; regex per participant (`Scheduler`, `Scadenzario`, `Outbox`, `Notifiche`, `Piattaforma`, `Operatore`); `tool_used: Skill` |
| `uml-sequence-diagram-complex` | The exploration prompt (the payment-demand flow), revised by the fair-case rules. | `file_exists`; regex per participant (`Finanza`, `Documenti`, `Comunicazioni`, `Notifiche`, `Messaging`, `Piattaforma`, `Operatore`, `Firmatario`); `tool_used: Skill` |

There is no model-judged grader. The baseline (`evals/run.sh uml-sequence-diagram --baseline`) runs before the skill exists. Names are neutral: no client, product or person names.

## Risks / Trade-offs

- **Tall pages.** Ninety-odd messages give a drawing 4000px or more tall, as in all three runs. → The head strip keeps the participants named; rows are as compact as the 10.5px minimum allows; the replies switch removes about a third of the rows.
- **Wide labels.** Long operation signatures widen gaps. → Wrapping at 32u bounds every gap; the frame scrolls sideways inside its own frame, never the page.
- **Shared changes regress the adopted types.** → Both shared additions are opt-in; ERD and the three UML fixtures are rendered before and after and their serialized SVG compared, and the reviewer puts them beside the sequence page.
- **The strip on touch screens and in narrow layouts.** → It follows the same scroll and zoom events as the frame; the reviewer checks it at 400px.
- **Tree model unfamiliar from logs.** A flat trace must be nested. → `references/model.md` gives the rule (nest by span or correlation id) and an example; the validator's messages name the path of the offending step.
- **A second engine to maintain.** The sequence layout shares nothing with the ELK layout. → It is the anchor of the interaction family, so three later types reuse it rather than adding their own.

## Migration Plan

The version goes 0.5.0 → 0.6.0 in both manifests. No token is added, so project themes need no change. Existing models are untouched. Rollback is reverting the merge commit.
