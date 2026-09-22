# Rubric 1.0.0

This release retains the original 12 phases but changes scoring semantics. Historical assessments must be rescored from their evidence before comparison. The repository's podcast-derived benchmark guide is historical inspiration, not a normative checklist or independently verified industry benchmark.

## Common levels

Apply these anchors to each phase's purpose below. Levels 2–5 are cumulative. Select the highest fully supported integer; do not interpolate or round a judgment into a half-point.

| Level | Label | Evidence needed |
| --- | --- | --- |
| 0 | Not Started | Explicit, current evidence that the team does not use AI for this phase. |
| 1 | Experimenting | At least one actual ad-hoc use; no established repeatable practice. |
| 2 | Emerging | A reusable method/tool/template and at least one demonstrated use, but regular team use is not established. |
| 3 | Established | Repeated use in the assessment window, a shared repeatable method, and a defined human or automated quality check. |
| 4 | Advanced | Level 3 plus an owned feedback loop: measured quality or outcomes lead to a documented change and subsequent checking. |
| 5 | AI-Native | Level 4 plus sustained adoption across the relevant team, coverage of its material use cases, and measured benefit with quality maintained over at least two review cycles. |

An unused template is evidence of preparation, not level 2. If its use is unconfirmed, mark unknown; if the team confirms no use, score 0. A detailed current interview can support levels 0–3 with `reported` confidence. Scores 4–5 require observed artifacts supporting their feedback/outcome claims. Unsubstantiated adjectives such as "fully AI-native" cannot support a score.

For incomplete higher-level evidence, retain the highest established lower level. Where equally credible sources contradict the core fact needed for any score, mark unknown and state the conflict. Prefer evidence matching the assessment window and scope; an old workflow is not proof of current use. Unknown dates reduce confidence; do not invent dates. An absent artifact is an evidence gap, not proof the practice does not exist.

## Phase purposes and examples

Examples show what to look for, not additional mandatory technologies. The common anchors determine the level.

| ID | Phase | Purpose and useful evidence |
| --- | --- | --- |
| 1 | Product Discovery & Market Research | AI helps find and validate opportunities. Research syntheses linked to source material, recurring discovery outputs, and decisions changed by findings. |
| 2 | Analyzing Customer Feedback & User Research | AI helps interpret real customer signals. Sampled classification accuracy, source-linked themes, recurring triage, and human follow-up. Synthetic personas alone do not establish real user research. |
| 3 | Competitive Analysis & Market Intelligence | AI helps evaluate alternatives and positioning. Dated comparisons informing decisions. For internal platforms, include build/buy choices, internal alternatives, and provider parity; public marketing or AEO is not required. |
| 4 | Requirements Gathering & PRD Writing | AI helps develop clear requirements. Reused drafting/review methods, requirements traceability, and corrections from downstream feedback. Voice input and named planning files are optional. |
| 5 | Metrics Definition & Success Criteria | AI helps define or interpret trustworthy measures. Validated definitions, baselines, checked analyses, and decisions tied to outcomes. Ordinary telemetry without AI use does not establish AI maturity. |
| 6 | Design & Prototyping | AI helps test alternatives before committing. User-tested prototypes, comparisons, and iteration. APIs, CLI behavior, and documentation experiences count for infrastructure teams. |
| 7 | Stakeholder Alignment & Communication | AI helps communicate accurate decisions and progress. Source-linked updates, meeting-to-decision records, audience review, and correction loops. |
| 8 | Developer Communication & Technical Specs | AI helps translate product intent into implementable contracts. Checked specs, engineering feedback, interface examples, and reuse. A second model is optional. |
| 9 | Building, Coding & Implementation | AI helps implement work within the team's remit. Repeated delivery, appropriate review/testing, defects and delivery outcomes. PMs need not own production coding; prototype implementation can count if in scope. |
| 10 | Testing, QA & AI Evals | AI output quality is checked against representative expectations. Cases with expected outcomes, recorded results, regression checks, failure-driven additions, and ownership. Ordinary software tests alone do not prove AI-output evaluation. |
| 11 | Launch, Growth & Distribution | AI helps launches achieve adoption and outcomes. Predefined landing criteria, checked adoption analysis, distribution/enablement, and post-launch changes. Internal adoption counts; a fixed channel count is not required. |
| 12 | Team Structure, Hiring & AI Adoption | The team enables responsible, effective AI use. Shared onboarding, access, quality expectations, adoption evidence, and measured improvement. Reorganization, hiring quotas, performance mandates, and under-resourcing are not prerequisites. |

## Status, confidence, and comparability

- `scored`: evidence supports an integer 0–5. Confidence is `observed` (artifacts), `reported` (specific interview only), or `mixed` (both).
- `unknown`: not enough current evidence, denied access, unverified use, or unresolved conflict. Score is null; confidence is `insufficient`. Include a targeted evidence request.
- `not_applicable`: explicitly outside this team's responsibilities during this window, after considering domain equivalents. Score is null; confidence describes the evidence for exclusion. Cite the scope decision. Do not use this to hide a weakness.

Default weight is 1 for each phase. A user may supply a complete map of positive weights **before** scoring; preserve and report it with its rationale. Do not infer weights from team stereotypes or optimize them after seeing scores. Unknown/N/A phases retain configured weights but are excluded from both aggregate numerators and denominators.

Report `scored_count / applicable_count` where applicable excludes N/A but includes unknown. Aggregates are partial if any applicable phase is unknown. If none are scored, both aggregates are null. Do not compare composites with different scope, window, rubric, coverage, or weights without explaining the mismatch. Prefer matched phase comparisons.
