from __future__ import annotations

import json

from prodkit_mcp_workflows.auth import issue_local_token
from prodkit_mcp_workflows.runner import WorkflowRunner
from prodkit_mcp_workflows.settings import Settings


def main() -> None:
    settings = Settings(token_secret="demo-secret", token_ttl_seconds=3600, budget_limit=5)
    token = issue_local_token(
        "local-developer",
        frozenset({"docs:search", "summary:write"}),
        secret=settings.token_secret,
        ttl_seconds=settings.token_ttl_seconds,
    )
    runner = WorkflowRunner(settings=settings)
    result = runner.replay_workflow("research_brief", token)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
