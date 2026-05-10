# Queue States

The local queue uses:

- `queued`
- `running`
- `succeeded`
- `failed`

The FastAPI app exposes queue state at `GET /runs/{run_id}` after a replay
call returns a run id.

Production queues should add retention, dead-letter handling, idempotency keys,
and operator-visible failure reasons.
