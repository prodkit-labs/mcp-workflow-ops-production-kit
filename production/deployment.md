# Deployment

Start local:

```bash
uvicorn prodkit_mcp_workflows.app:app --reload
```

Before remote deployment:

- replace local token secrets
- move queue, budget, and trace state to durable stores
- define retry and idempotency rules
- add authentication at the deployment boundary
- run tests, demo, and the public boundary scan
