# Roadmap

This roadmap describes the open reference project, not a commitment by any vendor.

## 0.1: Contracts and evaluation starter kit

- Reference architecture.
- MCP investigation-tool design.
- Canonical JSON Schemas for scope, evidence, coverage, and composite responses.
- Change Timeline specification.
- Read-only investigation and recovery-verification prompts.
- Synthetic incident fixtures and scoring rubric.
- Production-readiness and safety guidance.

## 0.2: Executable contract tests

- Validate example MCP responses against the published schemas.
- Add a small command-line eval runner.
- Add fixtures for dependencies, databases, SLO impact, ambiguous scope, and partial sources.
- Publish a provider-adapter interface.

## 0.3: Reference MCP server

- Read-only server against synthetic fixture data.
- `resolve_investigation_scope`.
- `get_incident_overview`.
- `get_change_timeline`.
- `verify_recovery`.
- Protocol-level and workflow-level tests.

## Later explorations

- Real observability-provider adapters.
- Evidence-bundle export.
- Bounded hypothesis templates.
- Similar-investigation retrieval with strict tenancy.
- Narrow preview-and-approve operation examples.

## Explicitly deferred

- A general autonomous-agent runtime.
- Infrastructure remediation owned by this project.
- A universal root-cause scoring system.
- Storage of model chain-of-thought.
