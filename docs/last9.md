# Example Evidence Backend: Last9

The core architecture in this repository is vendor-neutral. Last9 is one example of an observability backend that can supply the evidence layer.

Last9 exposes metrics, logs, traces, alerts, recorded change events, service summaries, deviations, dependency data, exceptions, database evidence, and dashboards through MCP. That maps to the raw-evidence layer described in the [reference architecture](architecture.md).

## Mapping

| Reference capability | Last9 evidence surface |
|---|---|
| Metrics and metadata | Prometheus-compatible instant/range queries and label discovery |
| Logs | Service logs and structured log pipelines |
| Traces | Service traces and structured trace pipelines |
| Alerts | Active alerts, alert configuration, rule logic, and observed rule state |
| Recorded changes | Change Events |
| Window comparison | APM service deviations |
| Topology | Service dependency graph |
| Error evidence | Exceptions, trace errors, and log evidence |
| Databases | Database inventory, metrics, query patterns, and slow queries |
| Presentation | Dashboards and snapshots |

The reference investigation primitives in this repository describe a higher-level contract that can be implemented over those sources. They should not be read as a statement that every proposed tool is generally available in Last9 today.

## Why the mapping matters

Raw observability access is powerful, but an agent still has to resolve identity, reconcile time, join sources, represent coverage, and select a bounded follow-up. Implementing the shared contracts close to the evidence backend can preserve authorization and source semantics while reducing repeated model work.

## Learn more

- [Last9](https://last9.io/)
- [MCP tool-design guide](mcp-tool-design.md)
- [Change Timeline](change-timeline.md)

Provider contributions are welcome when they map real capabilities and limitations without turning the core contracts into vendor-specific schemas.
