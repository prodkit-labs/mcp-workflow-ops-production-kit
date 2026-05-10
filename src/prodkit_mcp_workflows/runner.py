from __future__ import annotations

from typing import Any

from .auth import AuthError, authenticate_local_token
from .budget import BudgetError, InMemoryBudgetStore
from .queue import InMemoryWorkflowQueue, QueueError
from .registry import WorkflowError, WorkflowStep, get_workflow, list_workflows
from .settings import Settings, get_settings
from .trace import TraceRecorder


class WorkflowRunner:
    def __init__(
        self,
        *,
        settings: Settings | None = None,
        budget_store: InMemoryBudgetStore | None = None,
        queue: InMemoryWorkflowQueue | None = None,
        trace: TraceRecorder | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.budget_store = budget_store or InMemoryBudgetStore(limit=self.settings.budget_limit)
        self.queue = queue or InMemoryWorkflowQueue()
        self.trace = trace or TraceRecorder()

    def list_workflows(self) -> list[dict[str, object]]:
        return list_workflows()

    def queue_status(self, run_id: str) -> dict[str, object]:
        try:
            item = self.queue.get(run_id)
        except QueueError as exc:
            return {"ok": False, "error": str(exc)}
        return {
            "ok": True,
            "run_id": item.run_id,
            "workflow_id": item.workflow_id,
            "subject_id": item.subject_id,
            "queue_state": item.state,
        }

    def replay_workflow(self, workflow_id: str, token: str | None) -> dict[str, Any]:
        try:
            workflow = get_workflow(workflow_id)
        except WorkflowError as exc:
            return {"ok": False, "error": str(exc)}

        try:
            subject = authenticate_local_token(token, secret=self.settings.token_secret)
        except AuthError as exc:
            self.trace.record(
                subject_id=None,
                workflow_id=workflow_id,
                step_id="auth",
                tool_name="authenticate",
                outcome="denied",
                reason=str(exc),
            )
            return {"ok": False, "error": str(exc)}

        queue_item = self.queue.enqueue(workflow_id, subject.subject_id)
        self.queue.set_state(queue_item.run_id, "running")
        step_results: list[dict[str, str]] = []
        for step in workflow.steps:
            result = self._run_step(subject.subject_id, workflow_id, step, subject.scopes)
            if not result["ok"]:
                self.queue.set_state(queue_item.run_id, "failed")
                return {
                    "ok": False,
                    "run_id": queue_item.run_id,
                    "queue_state": "failed",
                    "error": result["error"],
                    "trace": self.trace.as_dicts(),
                }
            step_results.append({"step_id": step.step_id, "result": step.fixture_result})

        self.queue.set_state(queue_item.run_id, "succeeded")
        return {
            "ok": True,
            "run_id": queue_item.run_id,
            "queue_state": "succeeded",
            "results": step_results,
            "spent_units": self.budget_store.spent_units(subject.subject_id, workflow_id),
            "trace": self.trace.as_dicts(),
        }

    def _run_step(
        self,
        subject_id: str,
        workflow_id: str,
        step: WorkflowStep,
        scopes: frozenset[str],
    ) -> dict[str, str | bool]:
        if step.required_scope not in scopes:
            self.trace.record(
                subject_id=subject_id,
                workflow_id=workflow_id,
                step_id=step.step_id,
                tool_name=step.tool_name,
                scope_result="denied",
                budget_result="not_checked",
                queue_state="running",
                outcome="denied",
                reason="missing_scope",
            )
            return {"ok": False, "error": "missing_scope"}

        try:
            remaining = self.budget_store.consume(
                subject_id,
                workflow_id,
                step.estimated_cost_units,
            )
        except BudgetError as exc:
            self.trace.record(
                subject_id=subject_id,
                workflow_id=workflow_id,
                step_id=step.step_id,
                tool_name=step.tool_name,
                scope_result="allowed",
                budget_result="denied",
                queue_state="running",
                outcome="denied",
                reason=str(exc),
            )
            return {"ok": False, "error": str(exc)}

        self.trace.record(
            subject_id=subject_id,
            workflow_id=workflow_id,
            step_id=step.step_id,
            tool_name=step.tool_name,
            scope_result="allowed",
            budget_result="allowed",
            queue_state="running",
            outcome="allowed",
            reason="ok",
            metadata={"remaining_budget": str(remaining)},
        )
        return {"ok": True, "result": step.fixture_result}

    def incident_fixture(self) -> dict[str, object]:
        failed = [event for event in self.trace.as_dicts() if event["outcome"] == "denied"]
        return {"incident_count": len(failed), "events": failed}
