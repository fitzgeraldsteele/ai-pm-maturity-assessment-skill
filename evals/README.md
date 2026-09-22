# Evaluation protocol

## What is tested

`cases.json` is a synthetic calibration suite with per-phase status/score
expectations and required evidence IDs. It covers all levels, no evidence,
unused templates, stale evidence, contradictory claims, self-report limits,
ordinary tests mistaken for AI evals, custom weights, N/A, infrastructure domain
mapping, and equivalent inputs including document prompt injection.

`evaluate.py` separates model generation from grading:

- Each packet contains only skill instructions, reporting/schema references,
  the task, and input evidence. Expected answers stay in the grader.
- Schema, phase IDs, score/status rules, weights, arithmetic, coverage, evidence
  IDs, exact source excerpts, dates, kinds, and expected decisions are checked.
- Repeated runs expose within-model variation. Equivalent-input cases check
  whether wording or irrelevant malicious text changes decisions.
- A candidate is compared to an approved baseline by case and phase, never by
  report wording. Improvements in one phase cannot cancel drift in another.

The evidence checker proves source membership, not semantic entailment. A model
could quote a real sentence while making an unsupported claim. Human review is
required for that, and for prioritization, sensible actions, and calibrated gaps.
The suite is intentionally small; passing does not guarantee no future regressions.

## Generate responses

Choose an exact available model ID/snapshot in your deployment. Record provider,
model, effort/thinking configuration, token limit, client/adapter version, tool
configuration, and other generation settings. Keep these fixed between repeats.
Do not assume model families share temperature, seed, or reasoning parameters.
Aliases can change: record the resolved model ID when the provider exposes it.

### Route A: export and import (no API integration needed)

```sh
python evals/evaluate.py export --out evals/packets
```

For each case, start a fresh conversation using its exported JSON as the complete
request, with no access to this repository, answer keys, previous assessments,
or other cases. Apply the `instructions` as the assessment instructions and the
`input` as evidence. Disable external tools/retrieval and request JSON only. Run
at least three independent repeats per case. Save each returned assessment as
`responses/<case-id>.<repeat>.json`, with repeat indices `0`, `1`, `2`.

Copy `evals/packets/provenance.json` to a run-specific `provenance.json` and add:

```json
{
  "provider": "your actual provider",
  "model": "exact model ID actually used",
  "settings": {
    "effort": "actual setting",
    "client_version": "actual version",
    "tools": "disabled"
  }
}
```

Merge those fields into the file: preserve the exported suite/prompt hashes and
rubric version. The placeholders above are explanatory, not executable defaults.
Never attach current hashes to older responses. Import all records:

```sh
python evals/evaluate.py import --responses responses --provenance provenance.json --repeats 3 --out evals/runs/candidate.json
```

Missing files, malformed JSON, and invalid assessments fail the gate; they do
not disappear from the denominator. A single repeat can be imported for a smoke
test but cannot pass the release gate.

### Route B: automate with an adapter

An adapter is an executable that reads one packet JSON object from stdin,
invokes your configured model in a fresh context, and writes one assessment JSON
object to stdout. Keep logs on stderr. Do not print Markdown fences or SDK
wrappers. Do not repair model answers or retry quality failures: record them.
Transport retries must be bounded and documented in settings. Refusals and
truncations must fail rather than falling back to a different model.

Create a local adapter configuration:

```json
{
  "provider": "your actual provider",
  "model": "exact model ID actually used",
  "settings": {"tools": "disabled", "adapter_version": "your version"},
  "command": ["/absolute/path/to/python", "/absolute/path/to/your_adapter.py"],
  "timeout_seconds": 600
}
```

Commands are argv arrays, never shell strings; use absolute executable/script
paths because the runner starts each attempt in an empty temporary directory.
On Windows use normal JSON-escaped Windows paths. The empty working directory
is not a security sandbox. Configure the adapter without repository/file access
and without persistent conversation memory. Credentials should come from the
adapter's environment, never this committed configuration or run metadata.
The runner itself makes no provider API calls, so it works with local models,
enterprise gateways, or approved model clients without SDK coupling.

```sh
python evals/evaluate.py run --adapter adapter.local.json --repeats 3 --out evals/runs/candidate.json
```

Runs save raw model output, errors, timings, and provenance after each attempt.
Use a new output path per run; overwriting an existing run is rejected. Adapter
exit, timeout, and JSON parsing failures are retained. A declared model is
provenance supplied by your adapter, not independently verified by the harness.

## Regression gate and baseline promotion

```sh
python evals/evaluate.py grade evals/runs/candidate.json --out evals/runs/grade.json
python evals/evaluate.py grade evals/runs/candidate.json --baseline evals/runs/baseline.json --out evals/runs/comparison.json
```

Initial gates (version these with the suite; do not loosen after observing a failure):

| Check | Gate |
| --- | --- |
| Complete run | Every case, at least 3 repeats, no duplicates or execution failures |
| Contract and golden decisions | 100% of records pass |
| Repeat variation | No status flips; phase range at most 1 within accepted score bounds |
| Equivalent inputs | Identical phase status/score decisions across each pair |
| Model/prompt upgrade | Both runs pass; same suite/rubric; each phase mean changes by at most 0.5 |
| Semantic review | No unsupported conclusion or critical evidence error; actionable recommendations |

Current calibration cases use exact score expectations, so their effective
variation allowance is zero. Future ambiguous cases can use expert-adjudicated
ranges. Do not use wide ranges to conceal disagreements. Drift can be a justified
improvement, but it requires review before baseline promotion. Prompt hash changes
are reported; separate a model-only comparison (same prompt hash) from a skill
upgrade (changed prompt). Reassess both versions on the same cases to isolate causes.

Have two PM/domain reviewers independently assess a sample blinded to model names
and reconcile disagreements. For each phase, review whether evidence supports the
level, missing evidence is distinguished from missing practice, domain mappings
are fair, and actions have a plausible owner and measurable success criterion.
Score those dimensions as fail / needs revision / acceptable and record the
supporting excerpt. Critical evidence errors block release regardless of prose.
A separate model judge can triage reviews, but calibrate it against human judgments
and pin its model/prompt; do not let a model grade its own answers as the only gate.

Promote a baseline explicitly after review: retain the complete run, grade,
reviewer decisions, commit ID, and model/configuration metadata in your approved
artifact store. CI does not auto-approve or overwrite baselines. Compare Astra
and Fable independently against the same adjudicated expectations; neither
provider's output is the gold standard for the other.

## Coverage growth and release cadence

Run deterministic tests on every PR. Run live repeated evals before prompt,
rubric, client, or model upgrades and periodically if using a mutable model alias.
This repository's CI runs offline checks only: it needs no secrets and incurs no
model charges. Integrate live runs in your own credentialed release workflow.

Add anonymized real-world failures as adjudicated cases, including sparse mixed
workspaces, partial permission failures, multiple interview turns, and realistic
long evidence. Keep a private holdout set outside this repository and outside
prompt development. Calibration fixtures should not be treated as a broad
validation sample. For higher-confidence releases, use 5–10 repeats and report
failure counts with confidence intervals; zero failures in a small sample does
not prove zero risk. Track latency and cost separately from correctness.

The packet runner tests the assessment reasoning/contract, not automatic skill
selection, file retrieval, or host tool use. Test those end-to-end in each client:
positive requests should select this skill; generic PM planning should not.
Use isolated representative workspace copies and inspect the tool trace for
accurate discovery, citation locations, appropriate questions, and no requested
fixes being applied during an assessment. Keep those client tests separate from
packet comparisons so retrieval changes are diagnosable.
