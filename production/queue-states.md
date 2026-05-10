# Queue States

The local queue uses:

- `queued`
- `running`
- `succeeded`
- `failed`

Production queues should add retention, dead-letter handling, idempotency keys,
and operator-visible failure reasons.
