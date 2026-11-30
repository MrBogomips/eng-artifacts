# Design

## Context

Each of the six artifact `SKILL.md` files has a step 5, "Produce the page", that says the theme is `default` unless the user names another (`alt`, or the path of their own theme file) and runs `shared/scripts/artifact_page.py --theme <name|path>`. The assembler resolves a shipped name to `shared/themes/<name>.css`, otherwise treats the value as a file path relative to the working directory, and rejects an incomplete theme listing every missing token. Nothing remembers a choice between requests. See proposal.md for the motivation; the behavior is in `specs/project-theme/spec.md`.

## Goals / Non-Goals

**Goals:**
- One question per project, one line of state, the same theme for every artifact type.
- No context cost when the line exists: the skill runs one command and reads nothing more.
- File handling (which file, symlinks, section, path) done by code, tested, identical for every skill.

**Non-Goals:**
- No change to the assembler, the themes, the token set or any renderer.
- No per-artifact-type theme, no per-user theme (the line is project state, committed with the project).
- No migration of pages produced earlier: they keep the theme they were produced with until regenerated.

## Decisions

### D1. The recorded line

`- eng-artifacts theme: <theme>` under `## Artifacts`, `<theme>` being `default`, `alt` or a project-relative path with forward slashes (`docs/brand-theme.css`). The plugin name prefixes the key so the line reads unambiguously among other project instructions and another plugin can add its own line to the same section. A Markdown list item, not a front-matter key or a separate config file, because it is what an agent reads in project instructions and a person can edit it by hand. *Rejected:* a `.eng-artifacts.json` file (one more file in every project, invisible to a person reading the instructions); an absolute path (machine-specific, breaks for every other clone).

### D2. Which file

The project root is `git rev-parse --show-toplevel` from the working directory, or the working directory outside a repository. `AGENTS.md` first when it exists (projects that keep both usually make `CLAUDE.md` a symlink to it or an `@AGENTS.md` import), else `CLAUDE.md`, else a new `CLAUDE.md`: the file Claude Code reads, which is what the plugin targets. A symlink is resolved and its target written only when the target lies inside the project root; otherwise nothing is written and the skill says why. The question names the file, so creating `CLAUDE.md` is never a surprise. *Rejected:* asking a second question about which file to create (friction for one line); `CLAUDE.local.md` (personal, not shared with the project).

Reading looks for the line in `AGENTS.md` then `CLAUDE.md` and takes the first found, so a line a person moved to the other file still counts.

### D3. A shared script, `shared/scripts/project_theme.py`

Standard library only (python3 is already required by every skill).

- `project_theme.py get` prints the theme to pass to `--theme` (a shipped name as is, a path made absolute from the project root) and exits 0; when the line is absent it prints nothing and exits 3; when the line names a file that does not exist it prints the problem and exits 1.
- `project_theme.py set <theme>` validates the value (a shipped theme name, or an existing file inside the project root, stored relative to it), then adds or replaces the line as D1 and D2 say and prints the file written; a file outside the project is refused (exit 1) with the reason. It does not check tokens: the assembler does, and `set` runs only after a page was produced.
- Writing replaces the existing line in place; else appends the line under an existing `## Artifacts` heading (after the heading's last list item or directly after the heading); else appends `## Artifacts`, a blank line and the line at the end of the file, separated from the previous content by a blank line. Every other byte of the file is kept.

*Rejected:* the rules in prose in each `SKILL.md` (six copies, untested, more tokens on every trigger); a `--theme project` mode in the assembler (mixes project state into a pure page builder and would need the interactive question anyway).

### D4. The shared reference, `shared/references/theme-choice.md`

Read only when `get` exits 3 (line absent), exits 1 (recorded file missing) or the user asks to change the project's theme; not when a valid line exists and no change is asked. It holds: the question (three choices, the file the answer goes in, `default` recommended), the first-use precedence (a theme named in the request answers the question), the order "produce the page, then `set`" so a rejected theme is never recorded, what to do on rejection (show the missing tokens, ask again), the non-interactive rule, and how to change the project theme later (the user asks; run `set`). About 30 lines.

Each `SKILL.md` step 5 becomes, in substance: "**Choose the theme.** Always run `python3 \"${CLAUDE_PLUGIN_ROOT}/shared/scripts/project_theme.py\" get` first: it prints the project's theme. A theme the user names in this request wins for this page and leaves the recorded line unchanged. Read `${CLAUDE_PLUGIN_ROOT}/shared/references/theme-choice.md` only when `get` exits 3 (line absent: a theme named in the request then answers the first-use question and is recorded without asking), exits 1 (recorded file missing), or the user asks to change the project's theme." The assembler command then takes `--theme <theme>`. The changing-an-existing-diagram section keeps pointing to the produce step and needs no change.

### D5. Non-interactive runs

The skill cannot detect a headless session reliably from a script, so the rule is in the reference and phrased for the agent: when no tool to ask the user is available, or the run is an evaluation or headless session, use `default` and do not run `set`. `claude plugin eval` sessions (used by `evals/run.sh`) run headless in a fresh sandbox, so with-plugin arms keep producing default pages and write nothing; the without-plugin arm is unaffected. Graders check deliverables and skill use, not the instructions file, so no testbed changes.

### D6. Tests

- `tests/test-project-theme.sh`: fixture projects built in a temporary directory (git init where needed) covering: line absent (exit 3), line present in `AGENTS.md` and in `CLAUDE.md`, path made absolute from a subfolder, missing theme file (exit 1), `set` into `AGENTS.md` with `CLAUDE.md` a symlink (link kept), into an existing section, replacing a line, into a new `CLAUDE.md`, refusing a file outside the project and a symlink pointing outside, other lines byte-identical. BSD and GNU compatible.
- `tests/validate-theme-choice.sh`: the reference and the script exist, and every `skills/*/SKILL.md` that runs `artifact_page.py` names both `shared/references/theme-choice.md` and `shared/scripts/project_theme.py`; a failure names the `SKILL.md`.

### D7. Token roles

None added or changed; no artifact type consumes anything new.

### D8. Workflow

No visual review: no page changes appearance. The skill review (Phase 3a) covers the six `SKILL.md` files and the new reference. No evaluation: not a new skill and not a major refactoring. Version 0.8.0 (a minor: new behavior, compatible).

## Risks / Trade-offs

- [A person edits the line into an unexpected form] → `get` matches the key at the start of a list item, tolerates surrounding spaces, and treats anything else as absent, which only leads to the question being asked again.
- [Writing the user's instructions file is a side effect] → it happens once, after the user answered a question that named the file, and touches one line; the report says what was written.
- [A theme file renamed or deleted after recording] → `get` exits 1 with the path; the skill reports it and asks for a theme, recording the new answer only after a page is produced.
- [A headless run in a project that already has the line] → the recorded theme is used; only an absent line falls back to `default`. Evaluations run in empty sandboxes, so they stay comparable.

## Migration Plan

None for users: projects without the line get the question once. Rollback is reverting the change; recorded lines are then ignored.
