from __future__ import annotations

from typing import Any

from .auth import issue_local_token
from .runner import WorkflowRunner
from .settings import get_settings

try:
    from fastapi import Depends, FastAPI, Header
    from pydantic import BaseModel, Field
except ModuleNotFoundError:  # pragma: no cover
    Depends = FastAPI = Header = BaseModel = Field = None  # type: ignore[assignment]


if BaseModel is not None:

    class TokenRequest(BaseModel):
        subject_id: str = "local-developer"
        scopes: list[str] = Field(default_factory=lambda: ["docs:search", "summary:write"])


def create_app() -> Any:
    if FastAPI is None:
        raise RuntimeError("Install project dependencies to run the FastAPI app.")

    settings = get_settings()
    runner = WorkflowRunner(settings=settings)
    app = FastAPI(title="MCP Workflow Ops Production Kit", version="0.1.0")

    def bearer_token(authorization: str | None = Header(default=None)) -> str | None:
        if not authorization:
            return None
        prefix = "Bearer "
        return authorization[len(prefix) :] if authorization.startswith(prefix) else authorization

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/workflows")
    def workflows() -> dict[str, list[dict[str, object]]]:
        return {"workflows": runner.list_workflows()}

    @app.post("/demo/token")
    def token(request: TokenRequest) -> dict[str, str]:
        return {
            "access_token": issue_local_token(
                request.subject_id,
                frozenset(request.scopes),
                secret=settings.token_secret,
                ttl_seconds=settings.token_ttl_seconds,
            ),
            "token_type": "bearer",
        }

    @app.post("/workflows/{workflow_id}/replay")
    def replay_workflow(
        workflow_id: str,
        token_value: str | None = Depends(bearer_token),
    ) -> dict[str, Any]:
        return runner.replay_workflow(workflow_id, token_value)

    @app.get("/runs/{run_id}")
    def queue_status(run_id: str) -> dict[str, object]:
        return runner.queue_status(run_id)

    @app.get("/incidents")
    def incidents() -> dict[str, object]:
        return runner.incident_fixture()

    return app


app = create_app() if FastAPI is not None else None
