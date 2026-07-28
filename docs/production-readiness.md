# Production-Readiness Checklist

Use this checklist before exposing an AI SRE workflow to real production data. Write tools require every section, not only the mutation section.

## Product scope

- [ ] The supported user job is documented.
- [ ] Non-goals and unsupported questions are explicit.
- [ ] The agent can stop with insufficient evidence.
- [ ] Success is measured at the workflow level.

## Identity and time

- [ ] Service, environment, region, cluster, and datasource are distinct fields.
- [ ] Ambiguous identities return candidates.
- [ ] Scope never broadens silently.
- [ ] Explicit time-range precedence is documented and tested.
- [ ] All returned times are UTC with source semantics preserved.
- [ ] Maximum lookback and duration are enforced.

## Evidence

- [ ] Important observations have stable evidence references.
- [ ] Source-specific identifiers and timestamps are preserved.
- [ ] Empty, partial, failed, unauthorized, unsupported, and truncated are distinguishable.
- [ ] Relationships distinguish time, scope, co-movement, and causation.
- [ ] Raw drill-down is available for representative evidence.
- [ ] Composite responses are bounded and progressively disclosed.

## Authorization and privacy

- [ ] Organization is derived from authentication.
- [ ] Every composite source is authorized independently.
- [ ] Datasource and tenant scope remain attached to evidence.
- [ ] Unauthorized optional sources do not leak resource existence.
- [ ] Logs and traces are treated as untrusted input.
- [ ] Secret redaction is tested.
- [ ] Product analytics exclude customer evidence and queries.

## Reliability and performance

- [ ] Source timeouts and concurrency limits are configured.
- [ ] Partial results survive one optional-source failure.
- [ ] Retries are bounded and safe.
- [ ] Cardinality, dependency depth, and output size are capped.
- [ ] Truncation and pagination are deterministic.
- [ ] p50 and p95 latency are measured for every high-level tool.
- [ ] Source cost or query load is included in evaluation.

## Model behavior

- [ ] Tool descriptions fit the agreed context budget.
- [ ] Tool-selection tests cover the intended clients and models.
- [ ] The model cites evidence IDs for material claims.
- [ ] Prompts distinguish observation, inference, and unknown.
- [ ] Proximity alone never produces a causal claim.
- [ ] Telemetry prompt injection is included in the eval suite.

## Evaluations

- [ ] Contract and schema tests pass.
- [ ] At least ten incident fixtures cover normal and failure cases.
- [ ] Scope and chronology meet the agreed accuracy threshold.
- [ ] Every failed source is disclosed correctly.
- [ ] Healthy and no-evidence cases remain concise.
- [ ] Recovery verification includes inconclusive cases.
- [ ] Baseline comparisons use the same model, client, and permissions.
- [ ] An experienced SRE reviewed the gold behavior.

## Mutations

- [ ] Mutation tools are absent from the default investigation toolset.
- [ ] The owning system for each mutation is explicit.
- [ ] Target and expected state are required.
- [ ] Preview or dry-run exists where meaningful.
- [ ] Explicit approval is visible to the user.
- [ ] Idempotency is required and tested.
- [ ] State is rechecked at execution.
- [ ] Conflicts stop rather than silently adapt the action.
- [ ] Actions are reversible or time-bounded when possible.
- [ ] An immutable audit record is written.
- [ ] Independent recovery verification follows the action.

## Operations

- [ ] Tool and schema versioning policy is documented.
- [ ] Rollback and feature-disable paths are tested.
- [ ] On-call ownership exists for the MCP server and source adapters.
- [ ] Rate, error, latency, coverage, and truncation metrics are monitored.
- [ ] Write previews, approvals, conflicts, and executions are monitored.
- [ ] Security reporting and incident response are documented.

## Launch decision

- [ ] Remaining risks and accepted limitations are written down.
- [ ] Claims match measured behavior.
- [ ] “Root cause,” “resolved,” and “autonomous” language is evidence-supported or removed.
- [ ] A staged rollout and customer opt-out exist.
