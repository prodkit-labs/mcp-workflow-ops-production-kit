# Workflow Replay

Replay uses deterministic fixture steps so developers can inspect scope,
budget, queue, and trace behavior without remote services.

Production replay should define:

- workflow version
- step order
- input snapshot rules
- retry rules
- idempotency behavior
- approval boundaries for action tools
