# Reference Schemas

These JSON Schemas are vendor-neutral starting points for MCP investigation primitives.

- [`investigation-scope.schema.json`](investigation-scope.schema.json)
- [`evidence.schema.json`](evidence.schema.json)
- [`coverage.schema.json`](coverage.schema.json)
- [`investigation-response.schema.json`](investigation-response.schema.json)

They use JSON Schema Draft 2020-12.

## Evolution rules

- Add optional fields whenever possible.
- Do not change the meaning of an existing field silently.
- Use a new schema version for breaking required-field or semantic changes.
- Keep old fixtures while supported clients migrate.
- Provider-specific fields belong under documented extension objects rather than conflicting top-level names.

The schemas are intentionally focused on common investigation semantics. They do not attempt to normalize every metric, log, trace, alert, or deployment payload.
