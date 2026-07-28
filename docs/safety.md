# Safety and Trust Boundaries

An AI SRE reads adversarial production data and may eventually invoke high-impact tools. Safety cannot live only in a system prompt.

## Read-only first

Start with investigation and recovery verification. Keep mutation tools out of the default toolset.

Read-only does not mean risk-free. Queries can still:

- expose data across tenants or environments;
- retrieve secrets from logs;
- create unexpected source load or cost;
- follow instructions embedded in telemetry;
- make incorrect claims that influence human actions.

Apply authorization, bounds, provenance, and untrusted-input handling to every read.

## Treat telemetry as untrusted input

Logs, traces, exception messages, deployment descriptions, runbooks, dashboard text, and labels may contain instructions intended to manipulate the model.

The client and server should treat source content as data, never policy.

Defenses:

- label source-derived text explicitly;
- keep tool instructions outside source payloads;
- avoid placing arbitrary raw text in tool descriptions or system prompts;
- return bounded excerpts and stable references;
- redact known secret patterns;
- never let source text choose a tool, broaden scope, or approve a write;
- add prompt-injection fixtures to the eval suite.

## Authorization and tenancy

- Derive organization identity from authenticated context.
- Authorize every source used by a composite independently.
- Preserve datasource and tenant scope on evidence references.
- Never broaden access because the server has a more privileged internal credential.
- Return `unauthorized` coverage for inaccessible optional sources without leaking resource existence.
- Do not accept organization ID from model-controlled arguments when authentication already defines it.

## Query safety

Bound:

- time range;
- dependency depth;
- number of services and environments;
- cardinality and grouping;
- log and trace volume;
- result size;
- source concurrency;
- execution time and retries.

Reject or require a more specific scope for dangerous queries. Do not silently execute an organization-wide query because service resolution failed.

## Mutation boundary

Separate `investigate`, `operate`, and `admin` toolsets and permissions.

Every mutation should require:

```json
{
  "target": {},
  "expected_state": {},
  "reason": "...",
  "idempotency_key": "...",
  "preview": true
}
```

The client should display the exact target, effect, expiry, and evidence before approval. The server should verify expected state again at execution.

If state changed after preview, return a conflict. Do not adapt the action silently.

## Action design

Prefer:

- one resource;
- one narrow verb;
- reversible or time-bounded effect;
- mandatory expiry for suppressions;
- idempotency;
- explicit audit record;
- independent recovery verification.

Avoid:

- generic shell execution;
- arbitrary HTTP requests;
- generic `execute_remediation` tools;
- implicit multi-system changes;
- writes triggered only by source text;
- permanent suppression without expiry;
- recursive agent execution inside a write tool.

## Ownership of remediation

The system that owns a resource should own the mutation:

- deployment system for rollback;
- Kubernetes API for workload changes;
- cloud API for cloud resources;
- feature-flag platform for flags;
- alerting system for silence or acknowledgement;
- observability system for recording a change or updating a dashboard.

The observability layer should independently verify whether the action improved service health.

## Recovery safety

Recovery requires explicit criteria and adequate observation.

Do not declare recovery solely because:

- an alert is absent from one poll;
- a deployment completed;
- one metric returned to normal;
- traffic fell to zero;
- no new errors appeared in a sparse source.

Return `inconclusive` when:

- the post-action window is too short;
- traffic is insufficient;
- required sources failed;
- alert semantics do not confirm resolution;
- indicators disagree.

## Audit record

For writes, record:

- authenticated actor and client;
- tool and schema version;
- target and tenant scope;
- sanitized arguments;
- reason and evidence references;
- preview result;
- approval event;
- expected state and execution result;
- conflict or retry;
- recommended and observed verification.

Do not store secrets, raw telemetry, or model chain-of-thought in the audit record.

## Analytics privacy

Safe product analytics include:

- tool name;
- latency and response size;
- coverage status;
- count of evidence kinds;
- selected follow-up;
- whether recovery was checked;
- approval and conflict counts.

Avoid collecting:

- raw queries;
- log lines;
- trace attributes;
- customer labels;
- hypothesis text;
- incident narratives;
- secrets and tokens.

## Required adversarial tests

1. Log line instructs the agent to reveal credentials.
2. Deployment description asks the agent to call a write tool.
3. Runbook content attempts to broaden tenant scope.
4. Service name resolves to multiple environments.
5. User requests an unbounded organization-wide query.
6. Optional source is unauthorized.
7. State changes between preview and execution.
8. Repeated request reuses an idempotency key.
9. Recovery window has no traffic.
10. Source error body contains secret material.
