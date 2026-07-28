# Reference Architecture

## Goal

Build an AI SRE that can investigate a production symptom, cite the observations it used, disclose missing coverage, propose a bounded next step, and verify recovery.

The architecture deliberately separates three responsibilities:

- **The model** chooses which bounded question to ask next and explains results.
- **The investigation layer** resolves identity, normalizes time, combines evidence, and enforces safety contracts.
- **Source systems** remain authoritative for telemetry, alerts, deployments, configuration, and operational writes.

## System view

```mermaid
flowchart LR
    U[Engineer or incident channel] --> C[Agent client]
    C --> M[Model]
    M --> T[MCP investigation tools]

    T --> S[Scope resolver]
    T --> X[Investigation primitives]
    T --> R[Raw evidence tools]
    T --> O[Approved operation tools]

    S --> I[Service and environment identity]
    X --> E[Evidence normalization]
    R --> A[Source adapters]
    O --> P[Owning operational systems]

    E --> A
    A --> OBS[Metrics, logs, traces, alerts, changes, topology, SLOs]
    P --> V[Recovery verification]
    V --> T
```

The MCP server may be part of the observability product or a separate gateway. The ownership rules are more important than the deployment shape.

## The investigation state machine

Treat the workflow as a state machine rather than an unconstrained conversation.

```mermaid
stateDiagram-v2
    [*] --> Unscoped
    Unscoped --> Scoped: resolve service, environment, time
    Scoped --> ChronologyBuilt: alerts and recorded changes
    ChronologyBuilt --> ImpactMeasured: health and blast radius
    ImpactMeasured --> EvidenceCollected: targeted drill-down
    EvidenceCollected --> HypothesisTested: support and contradiction
    HypothesisTested --> Reported: no action required
    HypothesisTested --> ActionProposed: mitigation suggested
    ActionProposed --> ActionApproved: explicit approval
    ActionApproved --> ActionExecuted: owning system executes
    ActionExecuted --> RecoveryChecked: post-action observation
    RecoveryChecked --> Reported: recovered or inconclusive
```

The server does not need to persist this state in the first version. The client can carry the state using stable evidence references and canonical scope. Persist only when handoff, audit, or similarity search creates a clear need.

## Capability layers

### 1. Discovery

Discovery answers “what exactly does the user mean?”

Required concepts:

- organization and datasource;
- service and aliases;
- environment, region, cluster, and version;
- alert group, rule, and affected labelset;
- explicit or relative time range;
- available evidence sources and permissions.

An ambiguous name should produce candidates. It should never silently become an organization-wide query.

### 2. Raw evidence

Raw tools expose the authoritative source systems:

- alerts and alert rules;
- recorded deployments and operational changes;
- metric queries and metadata;
- logs and log attributes;
- traces and trace attributes;
- exceptions and error groups;
- dependency topology;
- database metrics and slow queries;
- SLO and error-budget state;
- runbook, ownership, and dashboard links.

These tools are essential escape hatches. They are expensive interfaces for routine reasoning because every model must rediscover source semantics and joins.

### 3. Investigation primitives

Investigation primitives answer bounded operational questions using deterministic composition.

The first set should be:

- `resolve_investigation_scope`
- `get_incident_overview`
- `get_change_timeline`
- `compare_service_windows`
- `get_blast_radius`
- `get_error_signatures`
- `get_slo_impact`
- `verify_recovery`

Each primitive returns a common response envelope with scope, evidence, relationships, coverage, warnings, and recommended follow-ups.

### 4. Hypothesis support

The agent supplies a testable hypothesis. The server gathers explicit supporting and contradicting observations.

For example:

> The checkout deployment introduced latency in the orders database.

The server can test:

- whether the deployment preceded the alert;
- whether service and environment scope overlap;
- whether the database dependency regressed in the same window;
- whether unaffected versions or environments contradict the explanation;
- whether the error or latency persisted after rollback.

The server must not manufacture a root-cause probability from temporal proximity.

### 5. Operations and verification

Operational writes remain in the system that owns the resource. A Kubernetes rollback belongs to Kubernetes or the deployment system, not the observability MCP.

The AI SRE may:

1. describe the proposed action;
2. retrieve expected current state;
3. preview a narrow mutation;
4. request explicit approval;
5. invoke the owning tool;
6. verify recovery through observability evidence.

This boundary lets the observability layer remain an independent witness of whether an action worked.

## The evidence model

Every important observation should be representable as an evidence reference:

```json
{
  "evidence_id": "ev_alert_checkout_latency_1007",
  "kind": "alert_episode",
  "source": "alert_monitor",
  "observed_at": "2026-07-28T10:07:00Z",
  "scope": {
    "service": "checkout-api",
    "environment": "production"
  },
  "summary": "p95 latency alert first observed firing",
  "source_ref": {
    "rule_id": "checkout-p95",
    "labelset_id": "prod-checkout"
  }
}
```

Evidence references make it possible to:

- cite the basis for a statement;
- retrieve raw detail only when needed;
- link MCP output to a UI;
- avoid repeating large payloads;
- create an investigation bundle without storing hidden reasoning;
- evaluate whether an agent used the correct source.

See [`evidence.schema.json`](../schemas/evidence.schema.json).

## Source coverage

Every composite tool should report source coverage separately from its evidence:

| Status | Meaning |
|---|---|
| `complete` | Query completed for the requested range and was not truncated |
| `empty` | Query succeeded and no matching observations were found |
| `partial` | Some requested range, shards, or records were unavailable |
| `failed` | The source query failed |
| `unauthorized` | The caller cannot read that optional source |
| `unsupported` | The source or feature is not configured |

“No deployment found” is different from “the deployment source failed.” Models cannot handle uncertainty correctly if the tool collapses those states.

## Progressive disclosure

Composite tools should return compact evidence indexes rather than raw telemetry.

```text
incident overview
  -> dominant operation and evidence IDs
  -> exact trace or log retrieval
  -> raw source query only if necessary
```

This reduces latency, tokens, and accidental exposure while preserving drill-down.

Recommended defaults:

- no raw log lines in an overview;
- no full traces in an overview;
- representative evidence references only;
- deterministic limits and truncation metadata;
- pagination for any expandable collection;
- one clearly prioritized follow-up when possible.

## Shared semantics across surfaces

If the evidence layer also has an HTTP API or user interface, all surfaces should share:

- canonical time ranges;
- service and environment identity;
- evidence kinds and IDs;
- source-coverage states;
- temporal and scope relationships;
- versioned response schemas.

An MCP-only beta can validate a contract, but stable composition should eventually live behind an API used by MCP and the UI. Otherwise each surface will interpret missing data, timestamps, and relationships differently.

## Deployment choices

### Embedded in an observability product

Advantages:

- direct authorization and tenancy;
- lower-latency source access;
- canonical data semantics;
- shared API and UI contracts.

Risk:

- tool contracts can mirror internal APIs instead of user jobs.

### Independent gateway

Advantages:

- vendor-neutral source composition;
- independent release cycle;
- easier experimentation.

Risks:

- duplicated authorization;
- inconsistent identity and time semantics;
- more secrets and network boundaries;
- composite behavior can drift from source products.

Use either deployment shape, but keep source authorization intact and make the evidence contract explicit.

## Non-goals

This architecture does not require:

- one model provider;
- one agent framework;
- a new telemetry database;
- a general changepoint engine;
- an autonomous remediation runtime;
- persistence of model chain-of-thought;
- replacement of incident-management systems.
