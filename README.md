# Build Your Own AI SRE

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Docs check](https://github.com/last9/build-your-own-ai-sre/actions/workflows/docs-check.yml/badge.svg)](https://github.com/last9/build-your-own-ai-sre/actions/workflows/docs-check.yml)

An open field guide, MCP contract kit, and evaluation starter set for building AI SREs that investigate production with evidence instead of guesses.

This repository is not another agent runtime. Bring your preferred model, framework, and operator integrations. The material here focuses on the harder interface between an agent and production observability:

- resolving the exact service, environment, alert, datasource, and time range;
- combining alerts, recorded changes, metrics, logs, traces, and topology;
- distinguishing missing evidence from a failed source;
- testing hypotheses without turning correlation into causation;
- requiring approval before operational writes;
- verifying that the system actually recovered.

The project was initiated by [Last9](https://last9.io/) and is designed to remain useful with any observability backend.

## The thesis

An AI SRE is not a chatbot connected to PromQL.

It is a bounded investigation loop with explicit contracts:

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

## Start here

1. Read the [reference architecture](docs/architecture.md).
2. Follow the [incremental build guide](docs/build-guide.md).
3. Use the [MCP tool-design rules](docs/mcp-tool-design.md).
4. Implement the four-tool minimum useful loop:
   - `resolve_investigation_scope`
   - `get_incident_overview`
   - `get_change_timeline`
   - `verify_recovery`
5. Run the included [incident evaluations](evals/README.md).
6. Complete the [production-readiness checklist](docs/production-readiness.md) before enabling write tools.

## Repository map

| Path | What it contains |
|---|---|
| [`docs/architecture.md`](docs/architecture.md) | Reference architecture and ownership boundaries |
| [`docs/build-guide.md`](docs/build-guide.md) | A staged path from read-only investigator to verified response |
| [`docs/mcp-tool-design.md`](docs/mcp-tool-design.md) | Tool contracts, response envelopes, and toolset design |
| [`docs/change-timeline.md`](docs/change-timeline.md) | The first high-value investigation primitive |
| [`docs/evaluation.md`](docs/evaluation.md) | Evaluation methodology, metrics, and failure taxonomy |
| [`docs/safety.md`](docs/safety.md) | Approval, authorization, write safety, and audit requirements |
| [`schemas/`](schemas/) | Vendor-neutral JSON Schemas for scope, evidence, and coverage |
| [`prompts/`](prompts/) | Model-agnostic workflow prompts |
| [`evals/fixtures/`](evals/fixtures/) | Synthetic incident fixtures with expected behavior |
| [`examples/tool-contracts.md`](examples/tool-contracts.md) | Example MCP requests and responses |

## What to build first

Start with a read-only investigator. It should be able to answer:

> What changed before this alert, what is affected, what evidence should I inspect next, and did the service recover?

Do not begin with autonomous remediation. A useful read-only AI SRE creates immediate value while producing the evals, scope contracts, permissions, and evidence model required for safer actions later.

The minimum differentiated loop is:

```text
scope -> overview -> timeline -> evidence drill-down -> recovery verification
```

Raw metric, log, and trace tools remain valuable escape hatches. They should not be the only interface for routine incident questions.

## Core principles

1. **Evidence over prose.** Return structured observations and references before narrative.
2. **Scope before query.** Never silently broaden a service, environment, datasource, or time range.
3. **Partial is a real result.** Empty, failed, partial, truncated, unauthorized, and unsupported are different states.
4. **Correlation is not causation.** Ordering and scope overlap are evidence, not proof.
5. **Progressive disclosure.** Return compact summaries and evidence IDs before raw payloads.
6. **Read-only by default.** Investigation tools and mutation tools belong in separate toolsets.
7. **Close the loop.** An investigation is incomplete until recovery is verified or explicitly inconclusive.
8. **Evaluate workflows, not endpoints.** Measure correctness, calls, tokens, causal restraint, and safety.

## Suggested MCP capability layers

| Layer | Purpose | Examples |
|---|---|---|
| Discovery | Resolve what the user means | capabilities, service identity, environment, datasource |
| Evidence | Retrieve source observations | alerts, changes, metrics, logs, traces, exceptions, topology |
| Investigation | Answer bounded incident questions | overview, timeline, blast radius, window comparison |
| Verification | Determine whether a mitigation worked | alert observation, RED comparison, SLO impact |
| Operation | Perform narrow approved writes | acknowledge, silence with expiry, record change |

See [MCP tool design](docs/mcp-tool-design.md) for the full contracts.

## What this project will not normalize

- One mandatory model or agent framework.
- One observability vendor.
- Automatic root-cause claims.
- Hidden chain-of-thought storage.
- A generic `execute_remediation` tool.
- Unbounded queries across every service and datasource.

## Project status

This is an early open design release. The contracts and fixtures are intended to improve through real incident implementations and public review. See the [roadmap](ROADMAP.md).

## Contributing

We welcome incident fixtures, tool-contract critiques, vendor adapters, safety improvements, and measured implementation reports. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

Please report security issues privately as described in [SECURITY.md](SECURITY.md).

## License

Apache License 2.0. See [LICENSE](LICENSE).
