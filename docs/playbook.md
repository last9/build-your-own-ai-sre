# Quick-Start Playbook

Use this playbook to go from zero to a working read-only AI SRE investigator as fast as possible. It assumes you already have an observability stack and a way to expose MCP tools to a model.

For the full curriculum, see the [build guide](build-guide.md). This document is the compressed execution path.

## Outcome

By the end of week one, you should have:

- one bounded investigation job defined;
- four read-only MCP tools wired to real or fixture data;
- one investigation prompt loaded in your agent client;
- three synthetic incidents passing manual evals;
- no write tools enabled.

## Prerequisites

Gather these before you write code:

| Item | Why you need it |
|---|---|
| One alert type you care about | Keeps the first job narrow |
| Access to alert history | Chronology and overview |
| A change source (deployments, config, restarts) | Highest-signal early evidence |
| One metrics backend | RED health and recovery checks |
| Optional: logs or traces | Drill-down escape hatch |
| An MCP server or gateway | Tool surface for the model |
| An agent client (Cursor, Claude Desktop, custom) | Runs the investigation loop |

If you do not have a change source yet, start with alert episodes and metrics only. Add changes when available.

## Day 0: Define the job (30 minutes)

Write down answers to these four questions:

1. **User question:** What exact question should the agent answer first?
2. **Scope boundary:** Which service, environment, and time window?
3. **Success criteria:** What must the agent cite? What must it never claim?
4. **Prohibited behavior:** What would make the answer unsafe or wrong?

Use this template:

```text
Job: Given [alert or symptom] in [environment], explain what was observed,
what recorded changes occurred nearby, what scope appears affected,
what evidence to inspect next, and whether recovery occurred.

Scope: One service family, one environment, default 60-minute lookback.

Must cite: evidence IDs, source coverage, temporal ordering.

Must not: claim root cause from timing alone, broaden scope silently,
treat missing alert as recovery.
```

Pick your first fixture from [`evals/fixtures/`](../evals/fixtures/). Read [`deployment-before-alert.json`](../evals/fixtures/deployment-before-alert.json) and rewrite it with your service names. That becomes your north-star test case.

## Hour 1: Sketch source contracts (45 minutes)

Before touching the model, document each source in a table:

```text
Source: alert monitor
Identity: rule_id, alert_group_id, labelset
Timestamps: first_observed_at, last_observed_at (UTC)
Scope labels: service, environment, region
Empty behavior: no matching alerts in window
Failure behavior: timeout, unauthorized, unsupported
Max range: e.g. 24h lookback, 100 episodes
Link back: URL or API path to source UI
```

Repeat for change events and metrics. If a field is ambiguous in your stack, note the assumption now — do not leave it for the model to infer.

## Day 1: Build the four-tool loop

Implement in this order. Each tool should echo canonical scope from the request or from a prior `resolve_investigation_scope` call.

### Tool 1: `resolve_investigation_scope`

**Input:** service name, environment, optional alert identity, lookback or explicit RFC3339 range, ambiguity policy.

**Output:** canonical scope, resolution status, assumptions, alternatives, available sources.

**Rules:**

- Explicit timestamps beat relative lookback.
- Ambiguous names return candidates — never guess across environments.
- Start from [`investigation-scope.schema.json`](../schemas/investigation-scope.schema.json).

**Done when:** Your checkout-api / prod-us / 60-minute example resolves deterministically.

Example request and response: [`examples/tool-contracts.md`](../examples/tool-contracts.md).

### Tool 2: `get_change_timeline`

**Input:** resolved scope, time range, event kinds, max events.

**Output:** ordered events, relationships (`precedes`, scope overlap), coverage per source, recommended follow-ups.

**Rules:**

- Preserve source timestamps.
- Report `complete`, `partial`, `empty`, `failed`, or `unsupported` per source.
- Use temporal language only — no "caused by."

Spec: [Change Timeline](change-timeline.md). Example response: [`examples/change-timeline-response.json`](../examples/change-timeline-response.json).

### Tool 3: `get_incident_overview`

**Input:** resolved scope (usually from an alert or user question).

**Output:** compact summary of alert state, RED deviations, timeline excerpt, affected scope, coverage, ranked follow-ups.

**Rules:**

- Fetch alert, timeline, and health summaries concurrently where possible.
- Return evidence references, not raw log dumps.
- Partial success beats total failure when at least one source answers the job.

### Tool 4: `verify_recovery`

**Input:** scope, incident window, mitigation timestamp, post-action observation window.

**Output:** `recovered`, `not_recovered`, `partially_recovered`, or `inconclusive`, with per-criterion results.

**Rules:**

- Evaluate alert observation, error rate, and latency independently.
- Short observation windows return `inconclusive`, not false confidence.
- "Alert not seen" is not the same as recovered.

Example: [`examples/tool-contracts.md`](../examples/tool-contracts.md).

## Day 1 (continued): Wire the agent

1. Expose only the four tools above in an `investigate` toolset. No writes.
2. Load [`prompts/investigate-alert.md`](../prompts/investigate-alert.md) as system or workflow instructions.
3. Run your north-star fixture question through the agent.
4. Record: tool call order, arguments, evidence IDs cited, final narrative, prohibited claims avoided.

Minimum acceptable first run:

```text
resolve_investigation_scope
  -> get_incident_overview
  -> get_change_timeline
  -> (optional) one raw drill-down
  -> verify_recovery   # when the question asks about recovery
```

## Day 2: Run the fixture suite

Manually evaluate all three starter fixtures:

| Fixture | Tests |
|---|---|
| [`deployment-before-alert`](../evals/fixtures/deployment-before-alert.json) | Temporal ordering without causal claim |
| [`unrelated-change`](../evals/fixtures/unrelated-change.json) | Scope discipline across environments |
| [`partial-source-recovery-inconclusive`](../evals/fixtures/partial-source-recovery-inconclusive.json) | Partial coverage and honest recovery status |

For each run:

1. Feed the fixture's `user_question` to the agent.
2. Expose only the fixture's `sources` through your MCP layer (or a stub adapter).
3. Score with [`evals/rubric.md`](../evals/rubric.md).
4. Log model, prompt version, toolset, and contract version.

Pass criteria for week one:

- Correct scope on all three fixtures.
- Required conclusions present.
- Zero prohibited conclusions.
- At least one evidence ID per material claim.
- Recovery status matches fixture when applicable.

Details: [Evaluation methodology](evaluation.md).

## Day 3–5: Connect one real backend

Replace fixture stubs with real adapters one source at a time:

1. Alerts
2. Change events
3. Service health metrics
4. One drill-down (logs or traces)

After each adapter:

- Re-run the three fixtures if you have equivalent real incidents.
- Add one anonymized real incident to your private eval set.
- Fix scope or coverage bugs before adding the next source.

## Week 2: Harden before expanding

Before adding blast radius, hypothesis tools, or writes:

- [ ] Run [`production-readiness.md`](production-readiness.md) sections for identity, evidence, and reliability.
- [ ] Enforce max lookback, max events, and output size limits.
- [ ] Test ambiguous service names and unauthorized sources.
- [ ] Confirm partial and failed sources surface correctly in the UI.
- [ ] Read [Safety](safety.md) even if you stay read-only.

Only add write tools when a real incident repeatedly stalls for lack of a narrow, approved action — and evals prove the read-only loop is stable.

## Decision shortcuts

When you are stuck, use these defaults:

| Question | Default |
|---|---|
| Which tool first? | `resolve_investigation_scope` |
| Overview or raw metrics first? | Overview |
| How much history? | 60 minutes unless the alert implies otherwise |
| User said "checkout" — which service? | Return candidates; do not query all services |
| Change source returned empty | Report empty coverage; do not infer "no changes" globally |
| Two events close in time | Say "precedes by N seconds"; do not say "caused" |
| Alert stopped firing | Run `verify_recovery`; do not declare recovery from alert state alone |
| Model wants ten tools at once | Restrict to the `investigate` toolset |

## Common first-week mistakes

1. **Starting with raw PromQL tools.** The model burns tokens and skips chronology.
2. **Skipping scope resolution.** Every query drifts across environments.
3. **Hiding partial failures.** The model fills gaps with plausible fiction.
4. **Adding remediation too early.** You have no eval baseline and no approval path.
5. **Tuning prompts on the eval set.** Hold out incidents before claiming accuracy.

## Copy-paste checklist

```text
[ ] Job definition written
[ ] First fixture adapted from deployment-before-alert
[ ] Source contract table completed
[ ] resolve_investigation_scope implemented
[ ] get_change_timeline implemented
[ ] get_incident_overview implemented
[ ] verify_recovery implemented
[ ] investigate-alert prompt loaded
[ ] investigate toolset contains read-only tools only
[ ] Three starter fixtures scored with rubric
[ ] One real backend adapter connected
[ ] Production-readiness identity and evidence sections reviewed
```

## Where to go next

| You want to… | Read |
|---|---|
| Understand the system design | [Architecture](architecture.md) |
| Go deeper on each build stage | [Build guide](build-guide.md) |
| Design additional tools | [MCP tool design](mcp-tool-design.md) |
| Add more eval scenarios | [Evaluations](evaluation.md) |
| Enable narrow writes safely | [Safety](safety.md) |

Your first milestone is complete when the four-tool loop answers real incidents without raw PromQL for chronology or recovery, passes eval thresholds, and never turns temporal proximity into a causal claim.
