# AI PM Maturity Assessment — 1.0.0

An evidence-based assessment of a product management team's AI practices across
12 lifecycle phases. Packaged for **Agent Plugins specification 1.0.0**, with a
native Codex manifest and a standalone skill for other Agent Skills clients.

The assessment distinguishes demonstrated use, interview claims, missing evidence,
and explicit non-adoption. Scores use common evidence thresholds rather than a
checklist of vendors, prompting techniques, or organizational restructuring.
This is a practice assessment, not an industry percentile or employee rating.

## Install and use

For an Agent Plugins 1.0 client, load this repository as the plugin directory,
or extract the release ZIP and load its `ai-pm-maturity-assessment-skill/` folder.
The portable entrypoint is root `plugin.json`; skills are discovered in `skills/`.
Use your client's local-plugin installation mechanism. Nothing runs on install:
there are no hooks, MCP servers, network dependencies, or model credentials.

For a standalone skill installation, copy the **entire**
`skills/ai-pm-maturity-assessment/` directory into your client's skills directory
(for example, `.claude/skills/` for a Claude project). References and the score
helper must travel with `SKILL.md`. This repository also keeps an identical
legacy copy at `.claude/skills/ai-pm-maturity-assessment/` for existing users.
Install only one copy per client to avoid duplicate discovery.

For Codex plugin loaders that use `.codex-plugin/plugin.json`, that compatibility
manifest points to the same canonical skill. It is not the portable 1.0 manifest.
The optional Copilot agent in `.github/agents/` uses the legacy skill path; copy
both the agent and complete legacy skill directory when using that route.
Client discovery conventions may differ; the ZIP's format has been validated,
but installation in every client is not claimed.

Example request:

> Assess our platform PM team's AI maturity for the last quarter using the
> documents in this workspace. Show evidence gaps separately from non-adoption,
> and recommend the three most useful improvements. Do not ask follow-up questions.

Ask for JSON to get the versioned [assessment contract](skills/ai-pm-maturity-assessment/references/assessment.schema.json).
Ordinary requests receive a readable report. For interview-only assessments,
provide concrete practices, cadence, review methods, and examples.

## Scores and coverage

| Score | Meaning |
| --- | --- |
| 0 | Confirmed no AI use |
| 1 | Ad-hoc experimentation |
| 2 | Reusable method with demonstrated use |
| 3 | Repeated shared workflow with quality checks |
| 4 | Owned, measured feedback loop with checked improvements |
| 5 | Sustained adoption, material use-case coverage, and measured benefit across review cycles |

Missing evidence is **unknown**, not zero. N/A requires an explicit scope reason
and consideration of domain equivalents. Phase scores are integers; confidence
is separate. Aggregates exclude unknown/N/A phases and always show coverage.
Weights default to equal and can be customized only before scoring.
See the [rubric](skills/ai-pm-maturity-assessment/references/rubric.md) for all
12 phases and the [reporting contract](skills/ai-pm-maturity-assessment/references/reporting.md)
for arithmetic, confidence, and deliverables.

## Develop, validate, package

Python 3.10+ is required for development tools; only the standard library is
needed by the installed skill's arithmetic helper. From the repository root:

```sh
python -m pip install -r requirements-dev.txt
python scripts/package.py sync
python scripts/package.py validate
python -m unittest discover -s tests -v
python scripts/package.py build
```

The build produces a reproducible ZIP and SHA-256 checksum in `dist/`. It includes
only manifests and the complete canonical skill, excluding eval answer keys,
local dependencies, historical documents, and duplicate discovery paths.
Edit `skills/` first; `sync` refreshes the legacy copy. CI fails if copies drift.
The checked-in official manifest schema enables offline validation; the validator
also checks local skill references and package containment.

## Evaluations

See [evals/README.md](evals/README.md) for repeated model runs, imports, regression
gates, baseline promotion, and human review. The harness accepts any model via a
JSON stdin/stdout adapter or exported responses, including Astra and Claude Fable.
It does not silently choose a different model or send private workspace evidence
to a provider. The included cases are synthetic.

```sh
python evals/evaluate.py export --out evals/packets
python evals/evaluate.py grade evals/runs/candidate.json --baseline evals/runs/baseline.json
```

Unit tests validate the harness and scoring rules. **They do not establish model
quality.** No Astra/Fable live baseline is included. Establish and review one
before claiming cross-model consistency or approving a model change.

## Migration and provenance

Release 1.0.0 shortens the skill entrypoint, extracts a normative rubric and
reporting contract, removes host-specific tool requirements, and makes scoring
and uncertainty explicit. This intentionally changes old scoring semantics:
rescore historical evidence before comparing scores.

The original podcast-based [benchmark guide](AI%20in%20Product%20Management%20%E2%80%94%20Lifecycle%20Rubric%20%26%20Benchmark%20Guide.md)
and [April 2026 example](examples/ai-pm-maturity-assessment-example.md) remain as
historical material, not current scoring instructions or regression goldens.
See [design notes and sources](docs/design.md). There is no license grant in the
original repository; this change does not invent one in the manifest.
