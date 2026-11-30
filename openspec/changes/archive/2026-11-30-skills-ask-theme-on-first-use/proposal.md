# Proposal

## Why

Every artifact skill produces its page with the `default` theme unless the request names another, so a project that wants `alt` or its own theme file has to say so in every request, and an artifact made without it no longer matches the project's other artifacts (issue MrBogomips/eng-artifacts#30). The theme is a project decision: it should be asked once and remembered where the project keeps its instructions.

## What Changes

- Every artifact skill (`erd`, `uml-class-diagram`, `uml-object-diagram`, `uml-package-diagram`, `uml-sequence-diagram`, `uml-use-case-diagram`, and every later one) looks for the **project's theme** before producing a page: one line `- eng-artifacts theme: <theme>` in the project's instructions file, under a `## Artifacts` section.
- **First use** is the line being absent. The skill then asks the user once which theme the project's artifacts use: `default`, `alt`, or the path of a project theme file. The answer is recorded as that line after the page is produced with it, so a theme the assembler rejects is never recorded.
- **Instructions file**: `AGENTS.md` at the project root when it exists, otherwise `CLAUDE.md`, otherwise a new `CLAUDE.md`. A file that is a symbolic link is never written through: its target is written when it lies inside the project, otherwise nothing is recorded and the user is told.
- **Precedence**: a theme named in a request is used for that artifact and leaves the recorded line unchanged; the line changes only when the user asks to change the project's theme. On first use, a theme named in the request answers the question and is recorded without asking.
- **Non-interactive runs** (no one to ask: `evals/run.sh`, `claude -p`, any headless session): `default`, and nothing is written, so evaluations stay comparable with earlier ones.
- A **shared script** `shared/scripts/project_theme.py` reads (`get`) and records (`set`) the line, so the file choice, the symlink rule, the section and the path handling are code, not prose in six `SKILL.md` files. A **shared reference** `shared/references/theme-choice.md` holds the question and the rules; each `SKILL.md` gains one short step that always runs `get` first and reads the reference only when the line is absent, its recorded file is missing, or the user asks to change the project's theme.
- A structural test checks that the reference and the script exist and that every artifact `SKILL.md` points to both; a test of the script covers `get` and `set` on fixture projects.
- Plugin version 0.7.0 to 0.8.0; `README.md` (Themes) and `AGENTS.md` (layout, change history) updated.

## Capabilities

### New Capabilities

- `project-theme`: the theme a project's artifacts are produced with, asked on first use, recorded as one line in the project's instructions file and reused by every artifact skill.

### Modified Capabilities

None. The artifact capabilities keep their requirements: which theme a page is produced with was never specified per type, and `visual-theme` (shipped themes, project theme file) is unchanged.

## Visual contract

The change touches no artifact type's drawing and no part of the shared visual language: it decides which existing theme a skill passes to the assembler.

| Invariant | How this change keeps it |
|---|---|
| VC-1 one style source | Not affected: the recorded line names a theme from `shared/themes/` or a project theme file; no style value is added or moved. |
| VC-2 semantic tokens | Not affected: no token name or value changes. |
| VC-3 same role, same look | Strengthened: every artifact of a project is produced with the same recorded theme. |
| VC-4 themable | Kept: any theme the user can pick is one the assembler already accepts, and an incomplete theme file is still rejected with its missing tokens, so it is never recorded. |
| VC-5 light and dark | Not affected: every theme the user can pick defines both modes. |
| VC-6 the switch | Kept: the page shell and its toggle are unchanged under every theme the user can pick. |

## Effectiveness

Not applicable: no artifact skill is added, and the change to the six existing skills is not a major refactoring (one step added, the rest unchanged). No evaluation runs; each skill keeps its last adopted evaluation. Evaluation runs are headless, so they keep producing pages with `default` and write no line.

## Impact

- Shipped: new `shared/scripts/project_theme.py` and `shared/references/theme-choice.md`; the six `skills/*/SKILL.md` (one step; the produce step takes the resolved theme); manifests to 0.8.0; `README.md` Themes section; the `Theme` lines of the skill READMEs that describe it.
- Not shipped: new `tests/test-project-theme.sh` and `tests/validate-theme-choice.sh` with fixtures; `AGENTS.md` (layout tree, change history).
- New spec: `openspec/specs/project-theme/` at archive time.
- Unchanged: `shared/scripts/artifact_page.py` and its `--theme` option, the themes, the renderers, the models, `evals/`.
- Stacks on the unmerged change `add-uml-use-case-diagram` (plugin 0.7.0, the sixth artifact skill).
