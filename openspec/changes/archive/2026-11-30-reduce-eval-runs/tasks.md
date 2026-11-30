# Tasks

## 1. Two runs per arm

- [x] 1.1 After the evaluation of `uml-sequence-diagram` in progress has finished, set the default of `evals/run.sh` to two runs per arm (the `RUNS` default and its header line); verify `bash -n evals/run.sh` and that its start line prints `2 runs per arm`.
- [x] 1.2 Set `runs: 2` in every `evals/<skill>/*/prompt.md` (erd, uml-class-diagram, uml-sequence-diagram); verify no testbed prompt still says `runs: 3`.
- [x] 1.3 Update `.claude/skills/skill-eval/SKILL.md` (case frontmatter, seeding step, defaults of the command) and `AGENTS.md` (the `evals/run.sh` description and a change-history row) to two runs per arm, keeping the exploration at three runs; verify no statement about evaluations still says three runs per arm.
- [x] 1.4 Run `bash tests/run-structural-tests.sh` and `openspec validate reduce-eval-runs --strict`; verify both pass.

## 2. Skill review

- [x] 2.1 Skill review (Phase 3a) of `.claude/skills/skill-eval/SKILL.md` with `skill-creator`, focused on how it describes its context management, edits applied directly, no tests and no evals; verify the structural tests and the change's validation still pass.
