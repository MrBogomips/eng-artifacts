# Evaluation results: uml-sequence-diagram

One entry per evaluation, newest last. Summaries only: raw runs and kept deliverables stay in the ignored `evals/results/` folder.

## 2026-11-30: baseline, before the skill exists

- Plugin version: 0.5.0
- Model: claude-opus-5-5; effort: medium (observed: medium); Claude Code: 2.1.332; runs per arm: 3
- Targets: tokens at least 20.0% lower, time at least 20.0% lower
- Classification: **baseline**

| Case | Arm | Tokens median (min-max) | Time s median (min-max) | Cost USD |
|---|---|---:|---:|---:|
| uml-sequence-diagram-complex | without | 1,794,261 (1,522,027-2,300,709) | 911.7 (783.6-917.4) | 9.3096 |
| uml-sequence-diagram-complex | with (no skill yet) | 1,879,035 (1,016,151-2,536,088) | 838.0 (715.2-992.4) | 8.9037 |
| uml-sequence-diagram-easy | without | 57,799 (54,407-82,600) | 85.8 (79.8-96.9) | 1.0844 |
| uml-sequence-diagram-easy | with (no skill yet) | 89,315 (56,890-91,436) | 99.0 (88.9-106.6) | 1.1852 |
| uml-sequence-diagram-medium | without | 343,601 (269,463-355,381) | 397.0 (394.1-400.7) | 3.5702 |
| uml-sequence-diagram-medium | with (no skill yet) | 357,460 (329,313-457,712) | 304.8 (269.4-318.1) | 2.9459 |
| **Total (sum of medians)** | without | 2,195,661 | 1394.5 | 13.9642 |
| **Total (sum of medians)** | with (no skill yet) | 2,325,810 | 1241.8 | 13.0348 |

Change with the plugin: tokens +5.9%, time -11.0%. Total cost of the evaluation: 26.9990 USD.

Deliverables: `evals/results/2026-11-30T13-29-50Z/` (ignored by git; one folder per case, arm and run).

Decision: n/a (baseline recording, before the skill existed)

<!-- Fill the decision line with `adopt`, `rework` or `reject` and the reason, after comparing the deliverables of both arms. -->
## 2026-11-30: evaluation

- Plugin version: 0.6.0
- Model: claude-opus-5-5; effort: medium (observed: medium); Claude Code: 2.1.332; runs per arm: 3
- Targets: tokens at least 20.0% lower, time at least 20.0% lower
- Classification: **meets target**

| Case | Arm | Tokens median (min-max) | Time s median (min-max) | Cost USD |
|---|---|---:|---:|---:|
| uml-sequence-diagram-complex | without | 2,914,776 (690,401-3,029,679) | 965.5 (673.2-1025.2) | 9.2960 |
| uml-sequence-diagram-complex | with | 245,658 (217,618-295,921) | 128.8 (116.6-142.4) | 2.0200 |
| uml-sequence-diagram-easy | without | 119,965 (55,691-149,338) | 112.7 (95.1-115.6) | 1.2429 |
| uml-sequence-diagram-easy | with | 94,555 (94,347-120,724) | 28.3 (26.7-30.5) | 0.6611 |
| uml-sequence-diagram-medium | without | 426,412 (407,631-490,337) | 451.6 (409.7-494.5) | 4.0779 |
| uml-sequence-diagram-medium | with | 134,237 (132,984-162,475) | 53.4 (52.3-54.9) | 0.9732 |
| **Total (sum of medians)** | without | 3,461,153 | 1529.8 | 14.6168 |
| **Total (sum of medians)** | with | 474,450 | 210.5 | 3.6543 |

Change with the plugin: tokens -86.3%, time -86.2%. Total cost of the evaluation: 18.2711 USD.

Deliverables: `evals/results/2026-11-30T15-58-06Z/` (ignored by git; one folder per case, arm and run).

Decision: adopt (2026-11-30). Meets target: tokens -86.3%, time -86.2%, every case lower in both, all checks passed. After this evaluation the found and lost dots were moved onto the edge of the interaction frame (a layout fix in the renderer, the person's finding); the person kept this evaluation as valid for the fixed version, since the fix does not change the skill text or the model.

<!-- Fill the decision line with `adopt`, `rework` or `reject` and the reason, after comparing the deliverables of both arms. -->
