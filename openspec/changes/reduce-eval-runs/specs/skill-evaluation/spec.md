## MODIFIED Requirements

### Requirement: Repetitions
Each case SHALL run two times per arm, and KPIs SHALL be reported as the median with the minimum and maximum, because single runs vary too much to compare.

#### Scenario: Spread reported
- **WHEN** an evaluation finishes
- **THEN** each KPI of each case and arm shows median, minimum and maximum over its runs

#### Scenario: Default repetitions
- **WHEN** a developer runs the evaluation command without a runs option
- **THEN** every case runs two times with the plugin and two times without it
