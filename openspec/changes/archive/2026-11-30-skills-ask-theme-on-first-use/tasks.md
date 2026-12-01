# Tasks

## 1. Project theme script

- [x] 1.1 Write `shared/scripts/project_theme.py` (standard library only) with `get` and `set <theme>` as design D1 to D3 say: project root from git or the working directory, `AGENTS.md` then `CLAUDE.md` then a new `CLAUDE.md`, a symlink's target written only inside the project, the line replaced in place or added under `## Artifacts` (section created when missing), paths stored relative to the root and returned absolute, exit codes 0, 3 (absent) and 1 (problem with the reason). Verify: `python3 shared/scripts/project_theme.py get` in a temporary empty folder exits 3 and prints nothing.
- [x] 1.2 Write `tests/test-project-theme.sh` with the fixture cases of design D6 (BSD and GNU compatible, no `grep -P`, no `sed -i`); verify it passes and that `bash tests/run-structural-tests.sh` runs it.

## 2. Shared reference and the six skills

- [x] 2.1 Write `shared/references/theme-choice.md` as design D4 says (the question with the three choices and the target file, first-use precedence, produce then `set`, a rejected theme asked again, the non-interactive rule, changing the project theme later), about 30 lines; verify it names no personal path and no harness path.
- [x] 2.2 In each of `skills/erd`, `skills/uml-class-diagram`, `skills/uml-object-diagram`, `skills/uml-package-diagram`, `skills/uml-sequence-diagram` and `skills/uml-use-case-diagram` `SKILL.md`, replace the "theme is `default` unless" sentence of the produce step with the choose-the-theme step of design D4 and pass the resolved theme to `--theme`; verify `grep -L "shared/references/theme-choice.md" skills/*/SKILL.md` prints nothing.
- [x] 2.3 Write `tests/validate-theme-choice.sh` (design D6); verify it passes, and fails naming the file when the pointer is removed from one `SKILL.md` in a temporary copy.
- [x] 2.4 Update the Themes section of `README.md` (the project theme is asked once and recorded in the project's instructions file; how to change it) and the `Theme` lines of the skill READMEs that describe the theme choice; verify `bash tests/test-docs.sh` passes.

## 3. Version and project instructions

- [x] 3.1 Bump the version to 0.8.0 in `.claude-plugin/plugin.json` and `marketplace.json`; update `AGENTS.md` (State: version 0.8.0; the layout lines for `shared/scripts/project_theme.py` and the new `shared/references/`; a change-history row for the project theme); verify `bash tests/validate-manifests.sh` passes.
- [x] 3.2 Check the behavior once in a scratch project under `_agents_workspace/skills-ask-theme-on-first-use/`: with `AGENTS.md` and a `CLAUDE.md` link, ask for an ERD (the question names `AGENTS.md`; answer `alt`; the line is written and the page uses alt), then a sequence diagram (no question, alt). Verify the line in `AGENTS.md`, the link intact, and the theme name in both pages.
- [x] 3.3 Run `bash tests/run-structural-tests.sh` and `openspec validate skills-ask-theme-on-first-use --strict`; verify both pass.

## 4. Skill review

- [x] 4.1 Skill review (Phase 3a) of the six artifact `SKILL.md` files and `shared/references/theme-choice.md` with `skill-creator`, focused on how they describe their context management (the reference read only when the line is absent, its file is missing or a change is asked), edits applied directly, no tests and no evals; report in `_agents_workspace/skills-ask-theme-on-first-use/03a_skill_review.md`; verify the structural tests and the change's validation still pass.

## Workflow follow-up

- No visual-reviewer pass (no page changes appearance) and no evaluation (no new skill, no major refactoring declared); each skill keeps its last adopted evaluation and README Performance section.
- Archive the change with `openspec-archive-change` as the last commit before merge, after `add-uml-use-case-diagram` is archived, then comment on issue MrBogomips/eng-artifacts#30 and close it once merged.
