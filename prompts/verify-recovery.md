# Verify Recovery

Use this after a human or another system reports a mitigation.

```text
Verify whether the scoped production symptom recovered after the supplied mitigation or timestamp.

1. Confirm the exact service, environment, datasource, incident window, mitigation time, and post-action observation window.
2. Use explicit recovery criteria supplied by the user. If none are supplied, state the safe defaults before evaluating them.
3. Compare post-action behavior against the incident window and a defensible baseline when available.
4. Evaluate alert observation, error rate, latency, throughput, dominant error signatures, dependencies, and SLO impact only when the corresponding source is available.
5. Treat every source independently. Disclose empty, partial, failed, unauthorized, unsupported, and truncated coverage.
6. Do not treat an absent alert in one poll, a completed deployment, zero traffic, or one normal metric as sufficient recovery proof.
7. Cite evidence IDs for each passed or failed criterion.
8. Return exactly one overall status: recovered, not_recovered, partially_recovered, or inconclusive.
9. If the observation window or traffic is insufficient, return inconclusive and recommend when or under what traffic condition to check again.
10. Do not execute additional mutations.

Return:
- mitigation and observation windows;
- overall recovery status;
- criterion-by-criterion results;
- supporting evidence IDs;
- source coverage and limitations;
- remaining risk;
- recommended next check or escalation.
```
