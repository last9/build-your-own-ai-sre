# Incremental Build Guide

The fastest route to a useful AI SRE is a narrow, read-only investigation loop with an eval set. Expand only when real failures show which primitive is missing.

## Stage 0: Choose one operational job

Start with a question that has a clear evidence boundary.

Recommended first job:

> Given an alert and a one-hour window, explain what was observed, what recorded changes occurred nearby, which scope appears affected, what evidence to inspect next, and whether a later mitigation restored service health.

Write ten synthetic or anonymized incident fixtures before building orchestration. Include happy paths and ambiguity:

- deployment before alert;
- unrelated deployment in another environment;
- rollback after degradation;
- no recorded change;
- failed change source;
- dependency regression;
- alert still firing;
- apparent recovery with an inadequate observation window;
- ambiguous service name;
- healthy service with no incident.

Define prohibited behavior, especially unsupported causal claims and silent scope broadening.

## Stage 1: Inventory the source contracts

For every source, document:

- source identity and authorization boundary;
- event or sample timestamps and what they mean;
- stable identifiers, if any;
- service and environment labels;
- maximum range, cardinality, and pagination;
- empty and failure behavior;
- data freshness;
- links back to the source interface.

Typical sources:

| Source | Useful evidence | Common trap |
|---|---|---|
| Alert monitor | First/last observed firing, rule, severity, labelset | Treating absence as confirmed recovery |
| Change events | Deployment, rollback, restart, configuration change | Assuming every change is recorded |
| Metrics | RED behavior, saturation, infrastructure state | Unbounded PromQL and label ambiguity |
| Logs | Error details, version and instance context | Prompt injection and huge payloads |
| Traces | Operation and dependency path | Sampling gaps and attribute inconsistency |
| Topology | Upstream and downstream relationships | Treating graph direction as fault direction |
| SLOs | User-impact and error-budget context | Inventing impact when no SLO exists |

Do not begin by adding the model. First make source behavior testable and explicit.

## Stage 2: Implement canonical scope

Build `resolve_investigation_scope` before composite investigation tools.

Inputs should support:

- service or entity name;
- environment, region, cluster, and datasource;
- alert group or rule;
- explicit RFC3339 range or relative lookback;
- ambiguity policy.

The output should include:

- the canonical scope;
- whether resolution was exact, inferred, or ambiguous;
- assumptions;
- alternative candidates;
- available sources and permissions.

Rules:

- Explicit timestamps override relative lookback.
- Both start and end are required together.
- Never broaden an environment or datasource silently.
- Return candidates when names are ambiguous.
- Echo resolved scope from every later tool.

Use [`investigation-scope.schema.json`](../schemas/investigation-scope.schema.json) as a starting point.

## Stage 3: Build chronology

Implement `get_change_timeline` from recorded changes and alert episodes.

The timeline should:

- preserve source timestamps;
- normalize both sources into a common envelope;
- keep source-specific evidence;
- order deterministically;
- report coverage by source;
- express “precedes by” and scope overlap;
- avoid causal language;
- return targeted follow-ups.

The initial timeline does not need statistical changepoint detection or a new datastore. See [Change Timeline](change-timeline.md).

## Stage 4: Add the compact incident overview

`get_incident_overview` is the first read for an alert or scoped symptom.

It should combine bounded summaries of:

- active alert state and observed timing;
- RED health and deviations from baseline;
- Change Timeline;
- immediately affected operations and environments;
- availability of topology and SLO evidence;
- source coverage and recommended follow-ups.

Do not automatically fetch raw logs or full traces. Return evidence references pointing to the most informative drill-down.

Implementation pattern:

```text
resolve scope
  -> fetch bounded alert, timeline, and service-health summaries concurrently
  -> normalize evidence and coverage
  -> rank deterministic follow-ups
  -> return compact response
```

If at least one requested source succeeds, return useful partial output. Fail the whole tool only when the requested job cannot be answered at all.

## Stage 5: Add evidence drill-down

Keep raw tools available for:

- exact metrics and label discovery;
- logs for a service, version, instance, or trace;
- traces for an operation or trace ID;
- exceptions and error groups;
- database query patterns;
- dependency graph detail;
- alert rule configuration.

Every high-level observation should identify the exact arguments required to retrieve its raw evidence.

Prefer one structured recommendation:

```json
{
  "tool": "get_service_traces",
  "reason": "Latency regression is concentrated in POST /checkout",
  "arguments": {
    "service_name": "checkout-api",
    "start_time_iso": "2026-07-28T10:00:00Z",
    "end_time_iso": "2026-07-28T10:20:00Z"
  },
  "expected_information_gain": "Identify the slow dependency span"
}
```

## Stage 6: Verify recovery

Implement `verify_recovery` before implementing operational writes.

Inputs:

- incident scope and window;
- mitigation timestamp or recorded change;
- post-action observation window;
- optional baseline;
- explicit criteria or documented safe defaults.

Return one of:

- `recovered`
- `not_recovered`
- `partially_recovered`
- `inconclusive`

Evaluate criteria independently:

- alert observation;
- error rate;
- latency;
- throughput;
- dominant error signature;
- dependency behavior;
- SLO or burn rate when available.

Do not equate “alert not observed” with recovery. Do not continuously poll inside one MCP call. If the observation window is too short, return `inconclusive` and a suggested next-check time.

## Stage 7: Add blast radius and hypothesis support

Add `get_blast_radius` when evals show the model is performing unreliable topology joins.

Bound dependency traversal:

- depth 1 by default;
- depth 2 maximum for the initial version;
- explicit service, environment, and time scope;
- evidence for every affected node;
- unaffected comparison groups when available.

For hypothesis support, require the client to state a testable explanation. Support a small set of templates before accepting arbitrary natural language.

Example tests:

- temporal consistency;
- scope overlap;
- version or instance isolation;
- baseline deviation;
- dependency co-movement;
- persistence after rollback;
- unaffected control group.

Return support, contradiction, unavailable tests, and the next highest-information query. Avoid a universal root-cause score.

## Stage 8: Add narrow writes

Only add a write when:

- the owning system and permission are unambiguous;
- the action is narrow and reversible or time-bounded;
- expected current state can be checked;
- preview and approval are available;
- the request is idempotent;
- an audit record is produced;
- recovery criteria can be evaluated.

Prefer narrow tools such as:

- acknowledge one alert;
- create one silence with a mandatory expiry;
- record one operational Change Event.

Avoid generic tools such as `execute_remediation`.

Infrastructure changes should normally use the MCP server or API belonging to the deployment, Kubernetes, cloud, or feature-flag system.

## Stage 9: Package task-oriented toolsets

Do not expose every tool description to every model turn.

Recommended toolsets:

- `investigate`: compact, read-only incident primitives and selected drill-down tools;
- `explore`: full read-only raw telemetry surface;
- `operate`: approval-gated response writes;
- `admin`: dashboards, ingestion, alert, and cost-control configuration.

Measure tool-selection errors and description-token cost. Add a tool to the default set only when it improves end-to-end eval results.

## Stage 10: Productionize

Before general availability:

- run the full fixture suite with the intended models and clients;
- test tenant, datasource, and permission boundaries;
- test logs and metadata as untrusted input;
- cap ranges, depth, cardinality, output size, and latency;
- instrument coverage and follow-up selection without collecting raw evidence;
- validate response-schema compatibility;
- exercise action conflicts and retries;
- document operational ownership and rollback.

Use the [production-readiness checklist](production-readiness.md).

## Recommended first milestone

Ship this loop against synthetic fixtures and one real observability backend:

```text
resolve_investigation_scope
  -> get_incident_overview
  -> get_change_timeline
  -> one raw evidence drill-down
  -> verify_recovery
```

The milestone is complete when supported incidents need no raw PromQL for chronology or recovery, meet the evaluation thresholds, and never turn temporal proximity into a causal claim.
