# MCP Workflow Ops Production Kit

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-workflow%20ops-009688)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

A local-first MCP workflow operations kit for replaying agent tool workflows
with tool budgets, queue states, trace events, and incident fixtures.

Most MCP examples show how to call tools. This repo focuses on what teams need
before workflows are allowed to run repeatedly: deterministic replay, scoped
steps, local tool budgets, queue state transitions, trace records, and incident
fixtures that work without paid services.

Ships today:

- Workflow registry with two fixture-backed workflows
- Local replay runner with scoped steps
- Per-subject and per-workflow tool budget checks
- In-memory queue states: `queued`, `running`, `succeeded`, and `failed`
- Trace events for each step decision
- Incident fixture output for denied workflow runs
- FastAPI endpoints for health, workflow discovery, token creation, replay, and
  incident inspection
- Local-only demo, tests, CI, package metadata, trust docs, production docs, and
  public boundary scan

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
python examples/local-only-demo/demo_client.py
```

Run the FastAPI app:

```bash
uvicorn prodkit_mcp_workflows.app:app --reload
```

List workflows:

```bash
curl -s http://127.0.0.1:8000/workflows
```

Create a local token:

```bash
curl -s http://127.0.0.1:8000/demo/token \
  -H 'content-type: application/json' \
  -d '{"subject_id":"local-developer","scopes":["docs:search","summary:write"]}'
```

Replay a workflow:

```bash
curl -s http://127.0.0.1:8000/workflows/research_brief/replay \
  -H "authorization: Bearer $ACCESS_TOKEN"
```

Inspect a run:

```bash
curl -s http://127.0.0.1:8000/runs/run_1
```

Generate trace fixtures:

```bash
python scripts/generate_trace_fixtures.py
```

Run the public boundary scan:

```bash
python scripts/scan_public_boundary.py
```

## Workflow Model

| Workflow | Steps | Required scopes | Budget units |
| --- | --- | --- | ---: |
| `research_brief` | `collect`, `summarize` | `docs:search`, `summary:write` | 3 |
| `incident_review` | `inspect`, `classify` | `trace:read`, `incident:write` | 3 |

## What This Is Not

This is not a hosted agent platform, a general MCP directory, or a replacement
for production incident tooling. It is a local reference kit for making MCP
workflow operations easier to test and audit before remote deployment.

## Production Guides

- [Production docs map](production/README.md)
- [Workflow replay](production/workflow-replay.md)
- [Tool budgets](production/tool-budgets.md)
- [Queue states](production/queue-states.md)
- [Trace events](production/trace-events.md)
- [Incident fixtures](production/incident-fixtures.md)
- [Deployment](production/deployment.md)
- [Observability](production/observability.md)
- [Troubleshooting](production/troubleshooting.md)

## License

MIT
