from prodkit_mcp_workflows.auth import issue_local_token
from prodkit_mcp_workflows.budget import InMemoryBudgetStore
from prodkit_mcp_workflows.runner import WorkflowRunner
from prodkit_mcp_workflows.settings import Settings


def token(scopes: frozenset[str]) -> str:
    return issue_local_token(
        "developer",
        scopes,
        secret="test-secret",
        ttl_seconds=60,
    )


def runner(limit: int = 5) -> WorkflowRunner:
    return WorkflowRunner(
        settings=Settings(token_secret="test-secret", token_ttl_seconds=60, budget_limit=limit),
        budget_store=InMemoryBudgetStore(limit=limit),
    )


def test_replays_workflow_successfully() -> None:
    workflow_runner = runner()
    result = workflow_runner.replay_workflow(
        "research_brief",
        token(frozenset({"docs:search", "summary:write"})),
    )

    assert result["ok"] is True
    assert result["queue_state"] == "succeeded"
    assert result["spent_units"] == 3
    assert len(result["trace"]) == 2
    assert workflow_runner.queue_status(result["run_id"])["queue_state"] == "succeeded"


def test_queue_status_denies_unknown_run() -> None:
    assert runner().queue_status("missing") == {"ok": False, "error": "run_not_found"}


def test_denies_missing_scope_and_creates_incident_fixture() -> None:
    workflow_runner = runner()

    result = workflow_runner.replay_workflow("research_brief", token(frozenset({"docs:search"})))

    assert result["ok"] is False
    assert result["queue_state"] == "failed"
    assert result["error"] == "missing_scope"
    assert workflow_runner.incident_fixture()["incident_count"] == 1


def test_denies_budget_exhaustion() -> None:
    result = runner(limit=2).replay_workflow(
        "research_brief",
        token(frozenset({"docs:search", "summary:write"})),
    )

    assert result["ok"] is False
    assert result["error"] == "tool_budget_exceeded"
