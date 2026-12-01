# Tasks

## 1. Baseline of the adopted types

- [x] 1.1 Before touching any code, produce the page of every valid fixture of `erd`, `uml-class-diagram`, `uml-object-diagram`, `uml-package-diagram` and `uml-sequence-diagram` with the `default` and `alt` themes into `_agents_workspace/add-uml-use-case-diagram/baseline/`, and record in headless Google Chrome the serialized SVG of each drawing in light and dark (D7); verify one SVG file per page and mode exists.

## 2. Shared actor figure

- [x] 2.1 Move `actorFigure` from `skills/uml-sequence-diagram/assets/uml-sequence-diagram.js` to `shared/uml/uml-notation.js` as `U.actorFigure`, with `U.actorSample()` and `U.ACTOR_HEIGHT` per D4, and make the sequence renderer call them; verify `bash tests/validate-style-source.sh` and `bash tests/run-structural-tests.sh` pass.
- [x] 2.2 Repeat 1.1 after the move and diff the SVG of every page and mode against the baseline; verify every diff is empty, and record the command and its result in the hand-off.

## 3. Use case model and validation

- [x] 3.1 Write `skills/uml-use-case-diagram/references/model.md`: every field of D1, the direction of each relationship kind, the multiplicity grammar, the modelling rules by source of D10, and one complete example; verify the example passes the validator of 3.2.
- [x] 3.2 Write `skills/uml-use-case-diagram/scripts/uml_use_case_diagram_model.py` with `validate(model) -> list[str]` per D1 and the `uml-use-case-diagram-artifact` requirements; add fixtures under `tests/fixtures/uml-use-case-diagram/` (valid: small with one actor and one use case, no subjects, two subjects with a use case outside, every relationship kind with conditions and extension points, box and abstract actors with stereotypes, six subjects; invalid: duplicate id across actor and use case, unknown notation, duplicate extension point, unknown subject, actor with a subject, association between two use cases, include between an actor and a use case, unknown extension point, include cycle, generalization cycle, self relationship, invalid multiplicity, seventeen subjects, position field) and `tests/test-uml-use-case-diagram-model.sh` asserting each message; verify it passes within `bash tests/run-structural-tests.sh`.

## 4. Use case renderer

- [x] 4.1 Write `skills/uml-use-case-diagram/assets/uml-use-case-diagram.json` (elkjs 0.11.1, same URL and integrity as the class diagram; `"shared": ["uml/uml-layout.js", "uml/uml-notation.js"]`) and `assets/uml-use-case-diagram.js` per D2, D3, D5, D6 and D8: ellipse use cases with the extension-point compartment, figure and box actors, subjects as zones, the four relationship kinds, ends fitted to the ellipse, hops, highlight, the relationships table, the legend (only what is drawn), the counts line, the detail levels (keys 1/2/3), the grid fallback with its notice, the error message on failure; extend `tests/test-assembler.sh` to build every valid use case fixture under the `default`, `alt` and a project theme copy; verify the tests pass.
- [x] 4.2 Check the drawing of the every-kind fixture in Google Chrome, default theme, light: every connector end at a use case lies on its ellipse outline (within half a stroke), no text leaves its ellipse, every use case lies inside its subject and no actor inside one, no label overlaps another label or a node; with elkjs blocked, the grid keeps each use case in its subject and shows the notice. Verify by a script reading the laid-out drawing model (`U.last`) and record its output under `_agents_workspace/add-uml-use-case-diagram/`.

## 5. Skill and sample

- [x] 5.1 Write `skills/uml-use-case-diagram/SKILL.md` per D10 (description triggering on use case diagram, actors and what they can do, functional requirements or user stories to draw, and changes to a diagram it produced; `python3` check; writes only `<name>.usecase.uml.json`; reads `references/model.md` once; runs the assembler; edits the model on follow-ups); verify `claude plugin validate . --strict` accepts the frontmatter.
- [x] 5.2 Write the sample model `evals/uml-use-case-diagram/sample/shop.usecase.uml.json` from the proposal's sample case (neutral names; two subjects, four actors with one box actor and one actor generalization, about ten use cases with an abstract one, extension points, include, extend with a condition and an extension point, use case generalization, multiplicities, a use case outside every subject); verify the skill's validator accepts it. Do not write `evals/uml-use-case-diagram/RESULTS.md`: the validation entry is written in 8.1.

## 6. Visual contract, manifests and project documents

- [x] 6.1 Update `.claude/skills/visual-contract/references/design.md` per D9: the use case notation in the UML bullet of "Notation shapes are fixed" and a "UML use case" column in the coherence map; verify no token name is added, every row the type uses is filled in the new column, and the wording names roles only.
- [x] 6.2 Bump the version to 0.7.0 in `.claude-plugin/plugin.json` and `marketplace.json`; update `AGENTS.md` (State: six artifact types and version 0.7.0; the layout line for the new skill and the actor figure in `shared/uml/`; model naming `<name>.usecase.uml.json`; the two commands for the type; a change-history row for the use case diagram, its notation and the shared actor figure); verify `bash tests/validate-manifests.sh` passes.

## 7. Reviews

- [x] 7.1 Visual-reviewer pass by the lean render matrix of the visual contract: the use case diagram as the affected type beside the class diagram, against VC-1 to VC-6, including the pinned highlight, the detail levels and the switch; the other types by the serialized-drawing diff of 2.2; verify the report's verdict is `pass`.
- [x] 7.2 Skill review (Phase 3a) of `skills/uml-use-case-diagram/SKILL.md` and its `references/` with `skill-creator`, focused on how the skill describes its context management, edits applied directly, no tests and no evals, report in `_agents_workspace/add-uml-use-case-diagram/03a_skill_review.md`; verify `bash tests/run-structural-tests.sh` and `openspec validate add-uml-use-case-diagram --strict` pass afterwards.

## 8. Validation (Phase 3c) and documentation

- [x] 8.1 Validation of `uml-use-case-diagram`: produce the sample page with the `default` and `alt` themes into `_agents_workspace/add-uml-use-case-diagram/sample/`, the person opens both and accepts or asks for a fix (two builder fix rounds at most, each verified in Google Chrome only on what it changes); on accept append the validation entry with `Decision: adopt (validated, not measured; derived from uml-class-diagram)` to `evals/uml-use-case-diagram/RESULTS.md`; the pages are never committed; verify `bash tests/test-derived-samples.sh` passes.
- [x] 8.2 Write `skills/uml-use-case-diagram/README.md` (front block with `summary:`, what it produces, inputs, options with the detail levels and themes, an example, requirements, the performance markers); after the validation run `python3 evals/kpi.py doc`; verify its Performance section and the root README skills table show the skill as not measured, derived from `uml-class-diagram`, the other skills' sections are unchanged, and `bash tests/run-structural-tests.sh` passes.

## Workflow follow-up

- Commit on `feature/add-uml-use-case-diagram` after the user's go-ahead.
- Comment on issue #23 with the summary and the change id; close it once merged and tick it on #14.
- Archive the change with the `openspec-archive-change` skill as the last commit before merge, only after the validation's adopt is recorded and the documentation shows it.
