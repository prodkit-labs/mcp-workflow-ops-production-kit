from __future__ import annotations

import json
from pathlib import Path

from prodkit_mcp_workflows.auth import issue_local_token
from prodkit_mcp_workflows.runner import WorkflowRunner
from prodkit_mcp_workflows.settings import Settings

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    settings = Settings(token_secret="fixture-secret", token_ttl_seconds=3600, budget_limit=5)
    runner = WorkflowRunner(settings=settings)
    token = issue_local_token(
        "fixture-developer",
        frozenset({"docs:search", "summary:write"}),
        secret=settings.token_secret,
        ttl_seconds=settings.token_ttl_seconds,
    )
    runner.replay_workflow("research_brief", token)
    events = runner.trace.as_dicts()
    for index, event in enumerate(events, start=1):
        event["request_id"] = f"fixture-request-{index}"
        event["timestamp"] = "2026-01-01T00:00:00+00:00"
    output = ROOT / "examples" / "fixtures" / "trace-events.jsonl"
    output.write_text(
        "\n".join(json.dumps(event, sort_keys=True) for event in events) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
