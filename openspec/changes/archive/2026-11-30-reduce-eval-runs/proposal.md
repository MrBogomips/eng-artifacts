## Why

An evaluation of a new artifact skill runs 3 cases x 2 arms x 3 runs, and the baseline before the build runs the same again: 36 agent sessions and about 50 USD per skill (the sequence diagram's baseline alone cost 27 USD). The person decided to run two repetitions per arm instead of three, to cut the time and cost of every future evaluation by a third.

## What Changes

- Each case runs **two** times per arm instead of at least three, in the baseline and in the final evaluation alike. KPIs stay the median (with two runs, the mean of the two) with the minimum and maximum.
- `evals/run.sh` defaults to two runs per arm; the testbed cases set `runs: 2`.
- The `skill-eval` harness skill and `AGENTS.md` state two runs per arm.
- Not changed: the exploration (`evals/sketch.sh`) still runs its complex prompt three times, because the person chooses one of three sketches; evaluations already recorded in `RESULTS.md` keep their three runs; the evaluation of `uml-sequence-diagram` in progress when this was decided keeps its three runs.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `skill-evaluation`: the Repetitions requirement goes from at least three runs per arm to two.

## Impact

- `evals/run.sh`, `evals/<skill>/*/prompt.md` (`runs:`), `.claude/skills/skill-eval/SKILL.md`, `AGENTS.md`.
- No plugin file, no artifact type, no token: the visual contract (VC-1 to VC-6) is not affected.
- A median of two runs is more sensitive to one unusual run (the complex case varied from 1.0 to 2.5 million tokens between runs); the report keeps the minimum and maximum so the spread stays visible.
