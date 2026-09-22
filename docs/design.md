# Design and maintenance notes

Reviewed against primary sources on 2026-09-22:

- [Agent Plugins 1.0.0 specification](https://agent-plugins.org/specification):
  portable root manifest, fixed skill discovery, closed manifest schema, and
  containment of package resources. `schemas/plugin-1.0.0.schema.json` is an
  unmodified copy of the [official schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json).
- [Agent Skills specification](https://agentskills.io/specification): skill
  frontmatter and self-contained reference/script layout.
- [OpenAI Astra guidance](https://developers.openai.com/api/docs/guides/latest-model):
  strong instruction following makes conflicting skill instructions consequential;
  specify the actual outcome and only necessary constraints.
- [Anthropic Fable 5 guidance](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5):
  reevaluate older scaffolding, keep scope clear, and ground completion claims in
  observed results. The assessment requests short evidence justifications, not
  internal thinking transcripts.

The model-neutral entrypoint leaves evidence gathering flexible while keeping
score semantics strict. This targets consistency in decisions without forcing
identical wording, host tools, provider APIs, or hidden reasoning styles.

The original rubric rewarded specific implementations (cross-model reviews,
parallel agents, all-AI code, compulsory restructuring) and mixed missing artifacts
with non-adoption. Those are now optional examples or removed as maturity
requirements. A stable common ladder measures demonstrated practice, checks,
feedback, adoption, and outcomes across the same 12 phases. Historical source
claims remain in the original guide and have not been reverified in this change.

The portable plugin version, skill metadata, JSON contract constant, and rubric
version currently all start at 1.0.0. Plugin packaging versions and rubric versions
are conceptually separate: packaging fixes need not change score semantics.
When changing rubric semantics, deliberately version the rubric/schema, amend
fixtures with reviewed labels, and create new baselines. Do not reinterpret old
runs under new evidence thresholds or silently compare changed denominators.

The Codex native manifest is an additional compatibility file. The portable
manifest contains no unsupported skill-path, hooks, or MCP keys. Installation
and marketplace publication are separate from building the package; this work
creates neither a personal marketplace entry nor an installed plugin.
