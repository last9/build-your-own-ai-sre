# Example Tool Contracts

These examples illustrate the common semantics. Provider implementations may add namespaced extension fields.

## Resolve scope

Request:

```json
{
  "service": "checkout",
  "environment": "prod",
  "lookback_minutes": 60,
  "ambiguity_policy": "return_candidates"
}
```

Response:

```json
{
  "schema_version": "1.0",
  "scope": {
    "time_range": {
      "start": "2026-07-28T09:30:00Z",
      "end": "2026-07-28T10:30:00Z"
    },
    "service": "checkout-api",
    "environment": "production",
    "region": null,
    "cluster": null,
    "datasource": "prod-us",
    "alert_group_id": null,
    "rule_id": null,
    "label_scope": {},
    "resolution": {
      "status": "resolved",
      "assumptions": ["checkout resolved to checkout-api", "prod resolved to production"],
      "alternatives": []
    }
  },
  "available_sources": ["alerts", "change_events", "metrics", "logs", "traces"]
}
```

## Change Timeline

Request:

```json
{
  "scope": {
    "service": "checkout-api",
    "environment": "production"
  },
  "start_time_iso": "2026-07-28T09:30:00Z",
  "end_time_iso": "2026-07-28T10:30:00Z",
  "kinds": ["change_event", "alert_episode"],
  "max_events": 100
}
```

The complete example response is [`change-timeline-response.json`](change-timeline-response.json).

## Verify recovery

Request:

```json
{
  "scope": {
    "service": "checkout-api",
    "environment": "production"
  },
  "incident_window": {
    "start": "2026-07-28T10:00:00Z",
    "end": "2026-07-28T10:20:00Z"
  },
  "mitigation_at": "2026-07-28T10:18:00Z",
  "post_action_window": {
    "start": "2026-07-28T10:20:00Z",
    "end": "2026-07-28T10:40:00Z"
  },
  "criteria": [
    {
      "indicator": "error_rate",
      "operator": "less_than",
      "threshold": 0.01
    },
    {
      "indicator": "p95_latency_ms",
      "operator": "less_than",
      "threshold": 500
    }
  ]
}
```

Response summary:

```json
{
  "status": "partially_recovered",
  "criteria": [
    {
      "indicator": "error_rate",
      "status": "passed",
      "value": 0.004,
      "evidence_ids": ["ev_metric_error_post"]
    },
    {
      "indicator": "p95_latency_ms",
      "status": "failed",
      "value": 620,
      "evidence_ids": ["ev_metric_latency_post"]
    }
  ],
  "warnings": [],
  "recommended_next_check_at": "2026-07-28T10:50:00Z"
}
```

The implementation should wrap verification evidence and coverage in the common investigation response envelope.
