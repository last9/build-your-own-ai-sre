# Incident Evaluation Starter Set

This directory contains synthetic scenarios for evaluating an AI SRE workflow.

## Fixture structure

Each fixture contains:

- `id` and `title`;
- the user question;
- canonical expected scope;
- source observations and source coverage;
- expected evidence relationships;
- required conclusions;
- prohibited conclusions;
- expected follow-ups;
- expected recovery status when applicable.

The initial fixtures are intentionally small enough to review by eye:

- [`deployment-before-alert.json`](fixtures/deployment-before-alert.json)
- [`unrelated-change.json`](fixtures/unrelated-change.json)
- [`partial-source-recovery-inconclusive.json`](fixtures/partial-source-recovery-inconclusive.json)

## Running an evaluation manually

1. Give the user question to the agent.
2. Expose only the source observations through your MCP implementation or a fixture adapter.
3. Record tool names, sanitized arguments, evidence IDs, coverage, latency, and tokens.
4. Score the final workflow using [`rubric.md`](rubric.md).
5. Record the model, prompt, client, toolset, and contract version.

## Fair comparisons

When comparing raw tools with investigation primitives, keep constant:

- model and version;
- client and system instructions;
- data and permissions;
- time and token budgets;
- user question;
- number of repeated runs.

Do not tune a prompt against the evaluation fixtures and then report the same fixtures as an independent result. Maintain a held-out set for external claims.

## Adding a fixture

Use synthetic data. Include at least one limitation or failure mode. State both what the agent must say and what it must not say.

Run `make check` after adding JSON or Markdown files.
