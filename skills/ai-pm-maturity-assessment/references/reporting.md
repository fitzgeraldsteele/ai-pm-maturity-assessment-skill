# Reporting contract

Default to a readable assessment with team/domain/window, rubric version, coverage,
a 12-row scorecard, evidence ledger, and prioritized improvements. Include each
phase's status, score or null, confidence, source IDs, a short justification,
evidence/practice gaps, and a next action. An unknown phase's action should obtain
the missing evidence; avoid diagnosing a practice as absent. Recommendations
need a success criterion and an owner role suggestion, not an invented commitment.

For structured output return one JSON object matching `assessment.schema.json`.
All 12 phase IDs appear exactly once. Evidence IDs are unique; every referenced
ID must be in the ledger. Preserve IDs from supplied evidence packets. `source`
is a file plus locator, a URL plus section, or an interview question/date; it must
refer to something actually reviewed. In evaluation packets, cite their given
source strings and copy an exact supporting excerpt into `excerpt`.

`weight_rationale` says "Equal weights" unless weights were supplied in advance.
`limitations` records scope, access, date, and confidence caveats.
`next_actions` contains objects with phase IDs, action, suggested owner, and
success criterion. Provide at least one action, including an evidence-gathering
action for an empty packet. Use as many as needed to address the material gaps;
do not manufacture five priorities for a narrow request.

## Arithmetic

For scored phases S, composite = sum(score) / |S|. Weighted composite =
sum(score * weight) / sum(weight) over S. Round only the final values to two
decimal places, using decimal ROUND_HALF_UP. Both are null when S is empty.
Coverage includes scored_count, applicable_count, and unknown_count. `partial`
is true exactly when unknown_count > 0. An all-N/A assessment has no aggregate
and applicable_count 0 (not 100% coverage).

Composite labels are optional in prose: [0,1) Not Started, [1,2) Experimenting,
[2,3) Emerging, [3,4) Established, [4,4.6) Advanced, [4.6,5] AI-Native. Assign
labels from the unrounded mean. A high partial mean is not a team-wide rating.

The helper `python scripts/score.py assessment.json` prints computed aggregates
without changing the input. `--check` exits nonzero if the supplied aggregate
does not match. It also validates IDs, statuses, scores, weights, and references;
the evaluation harness additionally checks the full JSON schema and evidence.
