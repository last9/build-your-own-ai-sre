# Build Your Own AI SRE

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Docs check](https://github.com/last9/build-your-own-ai-sre/actions/workflows/docs-check.yml/badge.svg)](https://github.com/last9/build-your-own-ai-sre/actions/workflows/docs-check.yml)

A hands-on guide for building an AI SRE that investigates production incidents with evidence instead of guesses.

This repository is not an agent runtime. You bring your own model, framework, and observability stack. What you get here is a curriculum: architecture, MCP tool contracts, prompts, schemas, and eval fixtures that teach the hard parts — resolving scope, combining evidence, testing hypotheses, and verifying recovery.

Initiated by [Last9](https://last9.io/). Designed to work with any observability backend.

## Quick start

**New here?** Start with the [Quick-Start Playbook](docs/playbook.md) — a day-by-day path to your first working read-only investigator:

1. Define one bounded investigation job (30 min)
2. Document your observability source contracts (45 min)
3. Implement the four-tool loop: scope → overview → timeline → verify recovery
4. Wire the [investigation prompt](prompts/investigate-alert.md) and run the [starter eval fixtures](evals/fixtures/)
5. Connect one real backend, then harden before adding writes

The playbook includes checklists, decision shortcuts, and common first-week mistakes.

## What you'll learn

By working through this material, you will learn to:

1. **Separate concerns correctly** — let the model choose the next question; let observability systems own identity, time, and evidence retrieval.
2. **Build a bounded investigation loop** — scope → chronology → impact → evidence → hypothesis → action → verification.
3. **Design MCP tools that agents can actually use** — structured responses, explicit coverage, no silent scope broadening.
4. **Avoid the common traps** — treating correlation as causation, equating "alert stopped" with recovery, unbounded PromQL across every service.
5. **Evaluate workflows, not endpoints** — measure correctness, tool efficiency, causal restraint, and safety before enabling writes.

## What an AI SRE is (and isn't)

An AI SRE is **not** a chatbot connected to PromQL.

It is a bounded investigation loop with explicit contracts between the model and production systems:

```mermaid
flowchart TD
    A[Alert or production question] --> B[Resolve investigation scope]
    B --> C[Establish chronology]
    C --> D[Measure impact and blast radius]
    D --> E[Collect supporting evidence]
    E --> F[Test a hypothesis]
    F --> G{Action required?}
    G -- No --> H[Report evidence and uncertainty]
    G -- Yes --> I[Preview and approve narrow action]
    I --> J[Execute in the owning system]
    J --> K[Verify recovery]
    K --> H
```

Language models are good at deciding which bounded question to ask next and explaining the result. Observability systems should own identity, time semantics, evidence retrieval, provenance, tenancy, and deterministic calculations.

## Learning path

Follow this order. Each step builds on the last.

| Step | What to do | Resource |
|---|---|---|
| 0 | Get going quickly with the day-by-day playbook | [Quick-Start Playbook](docs/playbook.md) |
| 1 | Understand the architecture and ownership boundaries | [Reference architecture](docs/architecture.md) |
| 2 | Walk through the staged build from read-only investigator to verified response | [Incremental build guide](docs/build-guide.md) |
| 3 | Learn how to design MCP tools agents can rely on | [MCP tool design](docs/mcp-tool-design.md) |
| 4 | Implement the four-tool minimum loop (below) | [Tool contracts](examples/tool-contracts.md), [schemas](schemas/) |
| 5 | Wire up the investigation prompts | [Prompts](prompts/) |
| 6 | Run evals against synthetic incidents | [Evaluations](evals/README.md) |
| 7 | Complete the production-readiness checklist before enabling writes | [Production readiness](docs/production-readiness.md), [Safety](docs/safety.md) |

## Build it in stages

The [build guide](docs/build-guide.md) walks through ten stages. Here is the condensed curriculum.

### Stage 0: Pick one job

Start with a single, bounded question:

> Given an alert and a one-hour window, explain what was observed, what recorded changes occurred nearby, which scope appears affected, what evidence to inspect next, and whether a later mitigation restored service health.

Write ten incident fixtures before writing orchestration code. Include deployments before alerts, unrelated changes, partial sources, and ambiguous service names. See [eval fixtures](evals/fixtures/) for examples.

### Stage 1: Document your sources

For every observability source, write down timestamps, identifiers, label semantics, pagination limits, empty behavior, and failure modes. Do this before adding the model.

### Stage 2: Implement scope resolution

Build `resolve_investigation_scope` first. Every later tool echoes the canonical scope. Never silently broaden environment, datasource, or time range. Use [`investigation-scope.schema.json`](schemas/investigation-scope.schema.json).

### Stage 3: Build chronology

Implement `get_change_timeline` from recorded changes and alert episodes. Preserve source timestamps, report coverage, express temporal ordering — but never causal language. See [Change Timeline](docs/change-timeline.md).

### Stage 4: Add the incident overview

Implement `get_incident_overview` as the first read for any alert. Combine bounded summaries of alert state, RED health, timeline, and affected scope. Return evidence references, not raw payloads.

### Stage 5: Add evidence drill-down

Keep raw metric, log, and trace tools as escape hatches. Every high-level observation should identify the exact arguments needed to retrieve its source evidence.

### Stage 6: Verify recovery

Implement `verify_recovery` before any write tools. Return `recovered`, `not_recovered`, `partially_recovered`, or `inconclusive`. Do not equate "alert not observed" with recovery.

### Stages 7–10: Expand carefully

Add blast radius, hypothesis testing, narrow approved writes, task-oriented toolsets, and production hardening only when evals show the gap. See the full [build guide](docs/build-guide.md).

## Your first milestone

Ship this loop against synthetic fixtures and one real observability backend:

```text
resolve_investigation_scope
  -> get_incident_overview
  -> get_change_timeline
  -> one raw evidence drill-down
  -> verify_recovery
```

You are done when supported incidents need no raw PromQL for chronology or recovery, pass the [evaluation thresholds](docs/evaluation.md), and never turn temporal proximity into a causal claim.

## Core principles to internalize

1. **Evidence over prose.** Return structured observations and references before narrative.
2. **Scope before query.** Never silently broaden a service, environment, datasource, or time range.
3. **Partial is a real result.** Empty, failed, partial, truncated, unauthorized, and unsupported are different states.
4. **Correlation is not causation.** Ordering and scope overlap are evidence, not proof.
5. **Progressive disclosure.** Return compact summaries and evidence IDs before raw payloads.
6. **Read-only by default.** Investigation tools and mutation tools belong in separate toolsets.
7. **Close the loop.** An investigation is incomplete until recovery is verified or explicitly inconclusive.
8. **Evaluate workflows, not endpoints.** Measure correctness, calls, tokens, causal restraint, and safety.

## Repository map

| Path | What it teaches |
|---|---|
| [`docs/playbook.md`](docs/playbook.md) | Day-by-day quick start to your first working investigator |
| [`docs/architecture.md`](docs/architecture.md) | System design and ownership boundaries |
| [`docs/build-guide.md`](docs/build-guide.md) | Staged path from read-only investigator to verified response |
| [`docs/mcp-tool-design.md`](docs/mcp-tool-design.md) | Tool contracts, response envelopes, and toolset design |
| [`docs/change-timeline.md`](docs/change-timeline.md) | The first high-value investigation primitive |
| [`docs/evaluation.md`](docs/evaluation.md) | How to measure correctness and safety |
| [`docs/safety.md`](docs/safety.md) | Approval, authorization, and audit requirements |
| [`schemas/`](schemas/) | Vendor-neutral JSON Schemas for scope, evidence, and coverage |
| [`prompts/`](prompts/) | Model-agnostic workflow prompts |
| [`evals/fixtures/`](evals/fixtures/) | Synthetic incidents with expected behavior |
| [`examples/tool-contracts.md`](examples/tool-contracts.md) | Example MCP requests and responses |

## MCP capability layers

As you build, organize tools into layers:

| Layer | Purpose | Examples |
|---|---|---|
| Discovery | Resolve what the user means | capabilities, service identity, environment, datasource |
| Evidence | Retrieve source observations | alerts, changes, metrics, logs, traces, exceptions, topology |
| Investigation | Answer bounded incident questions | overview, timeline, blast radius, window comparison |
| Verification | Determine whether a mitigation worked | alert observation, RED comparison, SLO impact |
| Operation | Perform narrow approved writes | acknowledge, silence with expiry, record change |

See [MCP tool design](docs/mcp-tool-design.md) for full contracts.

## What this guide will not teach you to build

- One mandatory model or agent framework.
- Automatic root-cause claims.
- A generic `execute_remediation` tool.
- Unbounded queries across every service and datasource.

Those patterns create confident-sounding agents that fail in production.

## Project status

Early open design release. Contracts and fixtures improve through real implementations and public review. See the [roadmap](ROADMAP.md).

## Contributing

We welcome incident fixtures, tool-contract critiques, vendor adapters, safety improvements, and measured implementation reports. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

Please report security issues privately as described in [SECURITY.md](SECURITY.md).

## License

Apache License 2.0. See [LICENSE](LICENSE).
