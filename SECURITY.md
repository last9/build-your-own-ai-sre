# Security Policy

## Reporting a vulnerability

Do not open a public issue for a security vulnerability.

Use GitHub's private vulnerability-reporting feature for this repository. Include:

- the affected file, schema, example, or future implementation;
- reproduction steps or a proof of concept;
- potential effect on authorization, tenancy, privacy, or operational safety;
- suggested mitigation when available.

If private vulnerability reporting is unavailable, contact the maintainers through the private security contact published by the owning GitHub organization.

## Particularly sensitive areas

- Tenant or datasource scope broadening.
- Authorization differences hidden by composite tools.
- Secrets or customer labels in tool responses, logs, fixtures, or analytics.
- Cross-tenant evidence references.
- Mutation tools that can execute without explicit approval.
- Idempotency, expected-state, or audit bypasses.
- Prompt injection through telemetry, logs, traces, runbooks, or change-event attributes.
- Unbounded queries that can cause denial of service or unexpected cost.

## Data in issues and fixtures

Only use synthetic data. Do not submit real credentials, customer identifiers, raw production telemetry, private incident reports, or proprietary runbooks.
