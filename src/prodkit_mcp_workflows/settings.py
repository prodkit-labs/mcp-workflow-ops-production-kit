from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    token_secret: str = "local-demo-secret"
    token_ttl_seconds: int = 3600
    budget_limit: int = 5


def get_settings() -> Settings:
    return Settings(
        token_secret=os.getenv("MCP_WORKFLOW_TOKEN_SECRET", "local-demo-secret"),
        budget_limit=int(os.getenv("MCP_WORKFLOW_BUDGET_LIMIT", "5")),
    )
