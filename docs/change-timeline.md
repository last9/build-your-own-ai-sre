# Change Timeline: The First Investigation Primitive

## The user question

> What changed before this alert fired?

An agent can attempt to answer by independently querying deployments, alerts, metrics, and logs. That approach forces every model to rediscover source schemas, time semantics, identity mappings, and failure behavior.

A Change Timeline solves the deterministic part once.

## V1 decision

Build a read model from:

- **recorded operational changes**, such as deployments, rollbacks, feature flags, scaling, restarts, and configuration changes;
- **observed alert episodes**, including first and last observed firing, rule, severity, and affected labelset.

V1 does not require:

- a query-time changepoint engine;
- a new timeline datastore;
- automatic root-cause claims;
- every log, trace, or metric anomaly as a timeline event;
- exact resolution timestamps when the alert source does not provide them.

The reasoning chain is:

```text
recorded intervention -> observed alert episode -> supporting telemetry -> causal hypothesis
```

Only the final step is open-ended reasoning. The timeline supplies chronology and scope evidence.

## Required language

Use:

- recorded change event;
- first observed firing at;
- last observed firing at;
- preceded by seven minutes;
- matching service and environment;
- no matching event was found in the queried source and range;
- source unavailable.

Avoid:

- the only change that happened;
- incident started at, unless the user defines the alert as the incident boundary;
- resolved at, without a confirmed resolution timestamp;
- deployment caused the alert;
- no changes happened, when only recorded events were queried.

## Tool contract

Suggested name:

```text
get_change_timeline
```

Suggested inputs:

- `lookback_minutes`, with a documented default and maximum;
- `start_time_iso` and `end_time_iso`, required together;
- `service_name`;
- `environment`;
- `alert_group_id`;
- `rule_id`;
- `event_name`;
- `kinds`, initially `change_event` and `alert_episode`;
- `max_events`.

Suggested output:

- resolved investigation scope;
- ordered evidence events;
- source coverage;
- deterministic relationships;
- warnings;
- structured drill-down recommendations;
- truncation metadata.

## Canonical event shape

```json
{
  "evidence_id": "ev_deployment_checkout_1000",
  "kind": "change_event",
  "source": "change_events",
  "observed_at": "2026-07-28T10:00:00Z",
  "scope": {
    "service": "checkout-api",
    "environment": "production"
  },
  "summary": "checkout-api deployment recorded",
  "attributes": {
    "event_name": "deployment",
    "version": "8f10c2a"
  },
  "source_ref": {}
}
```

Keep source-specific attributes. Do not flatten away alert rule identity, deployment version, or labelset evidence merely to make all rows look identical.

## Deterministic ordering

Sort by:

1. `observed_at` ascending;
2. stable source priority for equal timestamps;
3. evidence ID as a final stable tie-breaker.

Document the equal-time rule. Do not let map iteration or upstream response order affect output.

## Relationships

The timeline may derive:

- one event precedes another by an exact duration;
- events share service, environment, region, version, or another canonical scope dimension;
- a mitigation follows an alert episode;
- an event is outside the alert's scope.

Example:

```json
{
  "kind": "precedes",
  "from_evidence_id": "ev_deployment_checkout_1000",
  "to_evidence_id": "ev_alert_latency_1007",
  "details": {
    "delta_seconds": 420,
    "scope_overlap": ["service", "environment"]
  }
}
```

The relationship is evidence for a hypothesis. It is not the hypothesis itself.

## Partial results

Fetch independent sources concurrently.

- If both sources succeed, return complete or empty coverage for each.
- If one succeeds and one fails, return useful events plus failed coverage and a warning.
- Fail the tool only if every requested source fails or the input is invalid.
- Distinguish an empty source from a failed source.
- Report truncation and dropped malformed records.

## Recommended follow-ups

The timeline should not automatically query logs, traces, or deviations. It should recommend a bounded next step based on evidence.

Examples:

- inspect the alert rule configuration;
- compare the affected service against a baseline window;
- retrieve traces for the operation with the largest latency regression;
- retrieve logs for the deployment version;
- inspect a dependency whose error rate moved in the same interval.

## Evaluation cases

Test at least:

1. deployment before alert;
2. rollback after alert;
3. unrelated same-time deployment in another environment;
4. multiple changes with one scoped match;
5. no recorded change;
6. change source failure;
7. alert still firing;
8. legacy change labels;
9. same-minute events;
10. truncated results.

Score chronology, scope correctness, source coverage, uncertainty language, causal restraint, calls, tokens, and latency.

## When changepoint detection becomes relevant

Only add query-time changepoint detection when repeated investigations fail because:

> No explicit change or alert boundary exists, and locating an observed telemetry transition materially changes the investigation outcome.

General interest in anomaly detection is not sufficient. A statistical transition still does not replace recorded operational context, alert chronology, source coverage, or causal restraint.
