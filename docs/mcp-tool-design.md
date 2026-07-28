# Designing MCP Tools for an AI SRE

## Design for user jobs, not internal endpoints

An API wrapped one-to-one as an MCP tool provides access. It does not necessarily provide a good agent interface.

A model asked “what changed before this alert?” should not need to know:

- which metric stores deployment markers;
- how alert instances encode time;
- which service-label alias each source uses;
- whether an empty array means failure;
- how to join labelsets safely;
- which follow-up query is bounded and useful.

Expose raw tools for escape hatches, then add deterministic primitives for recurring investigation jobs.

## Use tools, resources, and prompts deliberately

### Tools

Use tools for bounded computation, retrieval, comparison, and mutation.

Examples:

- resolve a service and environment;
- build a timeline;
- compare two windows;
- retrieve one trace;
- verify recovery.

### Resources

Use resources for stable, addressable context:

```text
observability://services/{service}/{environment}
observability://alerts/{alert_group_id}
observability://rules/{rule_id}
observability://traces/{trace_id}
observability://evidence/{evidence_id}
```

Resources reduce repeated payloads and give models and interfaces stable retrieval paths.

### Prompts

Use prompts as optional workflow accelerators:

- investigate an alert;
- investigate a service regression;
- verify recovery;
- summarize an evidence bundle.

Do not depend on prompt text for authorization, approval, tenancy, or destructive-action safety. Enforce those in the server and client.

## Common input contracts

### Time

Every time-bounded tool should accept either:

- `lookback_minutes`, or
- `start_time_iso` and `end_time_iso` together.

Rules:

- Explicit start and end take precedence.
- Reject a lone start or end.
- Echo the resolved UTC range.
- Document maximum duration.
- Do not silently clamp a requested range; return a validation error or explicit warning.
- Preserve source-specific observation semantics in the response.

### Scope

Composite tools should accept a shared scope:

- organization is derived from authentication;
- datasource is explicit or resolved from an organization default;
- service is canonical;
- environment remains distinct from service;
- region, cluster, rule, and label scope are optional refinements;
- ambiguous names return candidates.

### Limits

Every collection needs:

- a documented default and maximum;
- deterministic ordering;
- truncation metadata;
- cursor pagination where users can continue;
- high-cardinality protection.

## Common response envelope

Composite tools should follow [`investigation-response.schema.json`](../schemas/investigation-response.schema.json).

Required concepts:

```json
{
  "schema_version": "1.0",
  "scope": {},
  "summary": {},
  "evidence": [],
  "relationships": [],
  "coverage": [],
  "warnings": [],
  "recommended_followups": [],
  "links": [],
  "truncated": false,
  "next_cursor": null
}
```

The `summary` is deterministic structured data. Avoid server-generated incident narratives that hide which observations support them.

## Relationships

Use explicit relationship kinds:

- `precedes`
- `follows`
- `same_scope`
- `partial_scope_overlap`
- `co_movement`
- `supports`
- `contradicts`
- `verification_of`

A relationship should include the evidence IDs, calculation, and confidence basis when applicable.

Do not include a generic `caused_by` relationship unless an authoritative external source explicitly recorded that causal determination.

Example:

```json
{
  "kind": "precedes",
  "from_evidence_id": "ev_deploy_1000",
  "to_evidence_id": "ev_alert_1007",
  "details": {
    "delta_seconds": 420,
    "scope_overlap": ["service", "environment"]
  }
}
```

## Coverage and errors

Composite tools need two levels of failure:

### Tool-level failure

Use when:

- input is invalid;
- scope cannot be resolved under the requested ambiguity policy;
- every required source failed;
- authorization denies the entire job.

### Source-level coverage

Use when one source is empty, partial, failed, unauthorized, or unsupported while the response still contains useful evidence.

Do not serialize internal credentials, upstream response bodies, stack traces, or tenant identifiers into model-visible errors.

## Core tool contracts

### `get_capabilities`

Returns permission-aware capabilities, source availability, supported schema versions, range limits, and feature flags. This complements MCP tool discovery with tenant-specific product state.

### `resolve_investigation_scope`

Returns canonical scope, assumptions, alternatives, and source availability. It must not query raw telemetry beyond what resolution requires.

### `get_incident_overview`

Returns bounded alert, service-health, timeline, and impact summaries. It should not fetch raw logs or full traces automatically.

### `get_change_timeline`

Returns recorded operational changes and alert episodes in a stable chronology with source coverage and temporal relationships.

### `compare_service_windows`

Returns regressions, improvements, throughput shifts, affected operations, baseline rationale, and evidence quality.

### `get_blast_radius`

Returns affected and unaffected scope groups plus bounded dependency evidence. Dependency traversal must have a strict depth limit.

### `get_error_signatures`

Returns normalized error groups with representative evidence references. Begin with one or two reliable sources before attempting cross-source normalization.

### `get_slo_impact`

Returns authoritative SLO and error-budget calculations. When no SLO exists, report unsupported or empty coverage rather than inventing user impact.

### `evaluate_hypothesis`

Accepts a client-supplied testable hypothesis. Returns supporting, contradicting, and unavailable checks. Begin with bounded hypothesis templates.

### `verify_recovery`

Compares incident, post-action, and optional baseline windows against explicit criteria. It returns recovered, not recovered, partially recovered, or inconclusive.

## Recommended follow-ups

Recommendations should be structured and executable:

```json
{
  "tool": "get_trace",
  "reason": "The representative error signature has a trace anchor",
  "arguments": {
    "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736"
  },
  "priority": 1,
  "expected_information_gain": "Locate the failing dependency span"
}
```

The server should rank recommendations using deterministic evidence, not execute an open-ended investigation recursively.

## Progressive disclosure and output size

Composite responses should generally remain below 12 KB before protocol overhead.

Return:

- counts and dominant groups;
- representative evidence IDs;
- exact source references;
- links and bounded retrieval arguments;
- truncation and cursors.

Do not return:

- hundreds of raw log lines;
- full traces with every span;
- dense metric matrices;
- duplicated source payloads;
- unbounded label maps.

## Tool descriptions

Tool descriptions are part of the product surface and the model context budget.

Each description should state:

- the user questions the tool answers;
- when to prefer another tool;
- time and scope semantics;
- important limitations;
- whether the tool reads or writes;
- the response shape at a useful level of detail.

Test descriptions with the intended models. Track incorrect tool selection and total description tokens.

## Task-oriented toolsets

Recommended separation:

| Toolset | Contents | Mutation allowed? |
|---|---|---|
| `investigate` | Scope, overview, timeline, comparison, verification, selected drill-down | No |
| `explore` | Full metrics, logs, traces, alerts, topology, database, dashboard reads | No |
| `operate` | Narrow incident-response writes | Yes, with approval |
| `admin` | Configuration and cost-control writes | Yes, with separate permissions |

Do not include mutation tools in the default investigation toolset.

## Write-tool contract

Every write should require:

- exact target;
- expected current state;
- human-readable reason;
- idempotency key;
- dry-run or preview when meaningful;
- explicit approval in the client;
- immutable audit context;
- conflict response when state changed;
- verification recommendation.

Avoid generic execution tools. Prefer a small verb with one resource and one reversible or time-bounded effect.

## Versioning

- Include `schema_version` in composite responses.
- Prefer additive optional fields.
- Do not change the meaning of an existing field silently.
- Version a tool or response when required fields or semantics break.
- Keep contract fixtures for old versions while clients migrate.

## Performance targets

Suggested starting targets:

- scope resolution p95 below 1 second;
- timeline p95 below 3 seconds;
- other bounded composites p95 below 5 seconds;
- raw drill-down governed by source-specific limits;
- independent sources fetched concurrently;
- default tool-description set retains at least 20% context-budget headroom.

Optimize end-to-end investigation calls and tokens, not only individual endpoint latency.
