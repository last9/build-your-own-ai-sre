# Contributing

Thank you for helping make production-facing AI systems more reliable and easier to evaluate.

## Good contributions

- Synthetic incident fixtures with clear expected behavior.
- Corrections to time, identity, coverage, or evidence semantics.
- MCP contract improvements that reduce ambiguity or tool-selection cost.
- Safety requirements derived from real operational failures.
- Provider mappings that keep the core contracts vendor-neutral.
- Reproducible measurements from an implementation.
- Documentation and accessibility improvements.

Please do not contribute private telemetry, customer identifiers, secrets, internal incident reports, or proprietary runbooks.

## Development workflow

1. Fork the repository and create a focused branch.
2. Make the smallest coherent change.
3. Add or update a fixture when behavior changes.
4. Run:

   ```bash
   make check
   ```

5. Explain the operational problem, contract change, and validation in the pull request.

## Design-change expectations

Changes to schemas or tool semantics should answer:

- What user question becomes easier or safer?
- Which sources and failure modes are represented?
- Is the behavior deterministic?
- Can an older client continue to read the response?
- What fixture demonstrates the change?
- Could the change broaden permissions or tenant scope?

Prefer additive schema evolution. Breaking changes require a versioned contract and migration note.

## Incident fixtures

All fixtures must be synthetic or irreversibly anonymized. A fixture should include:

- the user question;
- available source observations;
- unavailable or failed sources;
- expected scope;
- expected evidence relationships;
- prohibited conclusions;
- expected recovery status when applicable.

## Pull requests

Pull requests should remain focused. Include:

- a concise description of the change;
- why it matters to an AI SRE investigation;
- validation performed;
- compatibility or safety implications.

By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
