# Tasks

## 1. Testbed and baseline

- [x] 1.1 Seed `evals/uml-sequence-diagram/` from the exploration per design D13 and "Seeding the testbed from the exploration" in `skill-eval`: copy `_agents_workspace/explore-uml-sequence-diagram/cases/complex/` as `complex/`, write `easy/` and `medium/` from the brief by reducing it to a subset of its features, revise all three by the fair-case rules (names `uml-sequence-diagram-<case>`, `tags: [uml-sequence-diagram]`, `runs: 3`, `Skill` in `allowed_tools`, deliverable `sequence-diagram.html`, no mention of the plugin, neutral names only), and replace the sketch grader by `file_exists`, one `regex` per expected participant and a with-only `tool_used: Skill`; verify `claude plugin eval . --tag uml-sequence-diagram --runs 1 --ablation none` loads the three cases without schema errors (stop it once loading is confirmed).
- [x] 1.2 Run `bash evals/run.sh uml-sequence-diagram --baseline` before the skill exists; verify every baseline run produced `sequence-diagram.html` (the cases are fair; revise and rerun any case no arm satisfies) and that the baseline entry is in `evals/uml-sequence-diagram/RESULTS.md`.

## 2. Baseline of the adopted types

- [x] 2.1 Before touching shared code, produce the page of every valid fixture of `erd`, `uml-class-diagram`, `uml-object-diagram` and `uml-package-diagram` with the `default` and `alt` themes into `_agents_workspace/add-uml-sequence-diagram/baseline/`, and record through a headless browser the serialized SVG of each drawing and the page's focus order in light and dark; verify one SVG file per page and mode exists.

## 3. Shared page

- [x] 3.1 Add the `focusable` option of `A.hl.link` in `core.js` per D7 (tabindex, a `.focus-ring` following the connector, Enter and Space pinning, focus order after the nodes); verify with a throwaway fixture page that a focusable connector is reached by Tab and pinned by Enter with the ring visible in both themes and modes, and that the adopted types' focus order is unchanged against 2.1.
- [x] 3.2 Add `A.headStrip` to `chrome.js` and its classes to `page.css` per D6 (positioned under the page head, shown when a registered row has left the view, following the frame's horizontal scroll and zoom, redrawn on `A.redraw`, restyled with the mode); verify with the same throwaway page, in a browser, at desktop width and at 400px, that the strip appears, aligns with the drawing at 50%, 100% and 200% zoom, and disappears when the row is back in view.
- [x] 3.3 Add the interaction notation classes to `page.css` per D5 (`.lifeline`, `.frame`, `.frame-tag`, `.t-frame`, `.frame-sep`, `.note`, `.state-box`), using existing tokens only; verify `bash tests/validate-style-source.sh` passes and fails on an injected `#123456` in one of them.
- [x] 3.4 Repeat 2.1 and diff the SVG and the focus order of every adopted type's page and mode against the baseline; verify every diff is empty, and record the command and its result in the hand-off.

## 4. Sequence model and validation

- [x] 4.1 Write `skills/uml-sequence-diagram/references/model.md`: every field of D2, the step tree and how it gives activations and replies, found, lost, create, destroy, gates and `ref`, notes and states, boxes up to sixteen, the modelling rules by source of D12, and one complete example; verify the example passes the validator of 4.2.
- [x] 4.2 Write `skills/uml-sequence-diagram/scripts/uml_sequence_diagram_model.py` with `validate(model) -> list[str]` per D3 and the `uml-sequence-diagram-artifact` requirements; add fixtures under `tests/fixtures/uml-sequence-diagram/` (valid: a small call chain with replies, every message kind, every operator with nesting, two interactions with a `ref` and gates, an external `ref`, self message with steps, create and destroy, six boxes and a participant outside, no boxes; invalid: duplicate participant, unknown participant, message with neither end, reply on `async`, unknown operator, two operands in `opt`, create of a participant already used, step after destroy, unknown gate, `ref` cycle, seventeen boxes, position field, number field) and `tests/test-uml-sequence-diagram-model.sh` asserting each message; verify it passes within `bash tests/run-structural-tests.sh`.

## 5. Sequence renderer

- [x] 5.1 Write `assets/uml-sequence-diagram.json` (no external script; `uml/uml-layout.js` then `uml/uml-notation.js`) and `assets/uml-sequence-diagram-layout.js` per D4 (columns kept contiguous per box, gaps from heads and labels, wrapping at 32u, rows from the step tree, activations with nesting, fragment and `sd` frames, gates, boxes, stacked interactions); verify on the every-feature fixture that no label overlaps another label, a head or a tag, every frame contains its steps, nested frames are inset, every text is at least 10.5px at drawn size, and two layouts of the same model serialize identically.
- [x] 5.2 Write `assets/uml-sequence-diagram.js`: heads and actors, lifelines, bars, messages with their ends, numbers and labels, destroy, found and lost dots, frames and tags, guards, gates, notes, state boxes, zones, the head strip registration, highlight per D8 (participants, focusable messages, `ref` to its frame with scroll), the switches of D9 (keys `R`, `N`), the messages table, the legend (only what is drawn) and the counts line of D10, and the error message on failure; extend `tests/test-assembler.sh` to build every valid sequence fixture under the `default`, `alt` and a project theme copy; verify the tests pass and, opening the every-feature page in light and dark, record screenshots under `_agents_workspace/add-uml-sequence-diagram/`.
- [x] 5.3 Produce the page of the complex case's model (a model written for it by hand from `evals/uml-sequence-diagram/complex/prompt.md`, kept as a valid fixture) and check it against run 3 of the exploration; verify every feature of the proposal's "Features kept" table is present, the page opens at 100%, the head strip names the participants of the frame in view, and the `ref` to `Consegna avviso` scrolls to its frame.

## 6. Skill, visual contract, manifests and project documents

- [x] 6.1 Write `skills/uml-sequence-diagram/SKILL.md` per D12 (description triggering on sequence diagram, call flow, scenario, API flow, a trace or log to draw, and changes to a diagram it produced; `python3` check; output rule; writes only `<name>.sequence.uml.json`; reads `references/model.md` once; runs the assembler; edits the model on follow-ups); verify `claude --plugin-dir . -p` with the easy case's prompt produces a valid model and a page, and `claude plugin validate . --strict` accepts the frontmatter.
- [x] 6.2 Update `.claude/skills/visual-contract/references/design.md` per D11: the interaction notation in the UML bullet of "Notation shapes are fixed", the "UML sequence" column of the coherence map, the geometry line on lifelines and hops; verify no token name is added, every cell of the new column a role uses is filled, and the wording names roles only.
- [x] 6.3 Bump the version to 0.6.0 in `.claude-plugin/plugin.json` and `marketplace.json`; update `AGENTS.md` (State: five artifact types and version 0.6.0; the layout line for the new skill; model naming `<name>.sequence.uml.json`; the commands for the type; a change-history row for the sequence diagram, the interaction notation, the head strip and the keyboard reach of connectors); verify `bash tests/validate-manifests.sh` passes and no statement says the plugin draws structure only.

## 7. Review, skill review and evaluation

- [x] 7.1 Run `bash tests/run-structural-tests.sh`; verify it passes.
- [x] 7.2 Visual-reviewer pass: the sequence page beside the class diagram page, in the default and alternate themes, light and dark, at desktop and 400px, against VC-1 to VC-6, including the head strip, the keyboard reach of messages, the `ref` link, the switches and the toggle states; verify the report's verdict is `pass`.
- [x] 7.3 Skill review (Phase 3a): review `skills/uml-sequence-diagram/SKILL.md` and its `references/` with `skill-creator`, focused on how the skill describes its context management, edits applied directly, no tests and no evals, report in `_agents_workspace/add-uml-sequence-diagram/03a_skill_review.md`; verify `bash tests/run-structural-tests.sh` and `openspec validate add-uml-sequence-diagram --strict` still pass.
- [x] 7.3b Rework after the evaluation (the person's finding): place a found message's dot on the left edge of its `sd` frame and a lost message's dot on the right edge, per D4 and D5, the line crossing the lifelines in between; verify in Google Chrome only, default theme, light, on the payment-demand and every-feature fixtures, that every found and lost dot sits on its frame's edge, no label overlaps, the legend and table are unchanged, and `bash tests/run-structural-tests.sh` passes. The evaluation already recorded in 7.4 stays valid only if the person agrees that the fix does not change what it measured; otherwise run it again.
- [x] 7.4 Evaluate the final skill with `bash evals/run.sh uml-sequence-diagram`; give the user the report and the deliverable paths of both arms; record the user's decision (`adopt`, `rework` or `reject`) and reason in `evals/uml-sequence-diagram/RESULTS.md`; verify the entry is sanitized and the decision is `adopt` before going on.

## 8. Documentation of capabilities and performance

- [x] 8.1 Write `skills/uml-sequence-diagram/README.md` (front block with `summary:`, what it produces, inputs, options including the switches and themes, an example, requirements, the performance markers); verify the links resolve and nothing is written between the markers by hand.
- [x] 8.2 After the `adopt`, run `python3 evals/kpi.py doc`; verify the skill's Performance section and the root README skills table show the adopted evaluation, and `bash tests/run-structural-tests.sh` passes (its docs test included).

## Workflow follow-up

- Commit on `feature/add-uml-sequence-diagram` after the user's go-ahead.
- Comment on issue #21 with the summary and the change id; close it once merged, and tick #21 in the checklist of #14.
- Archive the change with the `openspec-archive-change` skill as the last commit before merge, only after the `adopt` is recorded and the documentation shows it.
