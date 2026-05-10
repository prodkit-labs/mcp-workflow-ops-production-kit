from __future__ import annotations

from dataclasses import dataclass


class WorkflowError(Exception):
    """Raised when a workflow cannot be selected or replayed."""


@dataclass(frozen=True)
class WorkflowStep:
    step_id: str
    tool_name: str
    required_scope: str
    estimated_cost_units: int
    fixture_result: str


@dataclass(frozen=True)
class WorkflowDefinition:
    workflow_id: str
    description: str
    steps: tuple[WorkflowStep, ...]


WORKFLOWS: dict[str, WorkflowDefinition] = {
    "research_brief": WorkflowDefinition(
        workflow_id="research_brief",
        description="Replay a local research workflow with two MCP-style tool calls.",
        steps=(
            WorkflowStep("collect", "search_docs_fixture", "docs:search", 1, "docs_collected"),
            WorkflowStep(
                "summarize",
                "write_summary_fixture",
                "summary:write",
                2,
                "summary_written",
            ),
        ),
    ),
    "incident_review": WorkflowDefinition(
        workflow_id="incident_review",
        description="Replay a denied-tool incident review workflow.",
        steps=(
            WorkflowStep("inspect", "read_trace_fixture", "trace:read", 1, "trace_loaded"),
            WorkflowStep(
                "classify",
                "classify_incident_fixture",
                "incident:write",
                2,
                "incident_opened",
            ),
        ),
    ),
}


def get_workflow(workflow_id: str) -> WorkflowDefinition:
    try:
        return WORKFLOWS[workflow_id]
    except KeyError as exc:
        raise WorkflowError("workflow_not_registered") from exc


def list_workflows() -> list[dict[str, object]]:
    return [
        {
            "workflow_id": workflow.workflow_id,
            "description": workflow.description,
            "steps": [
                {
                    "step_id": step.step_id,
                    "tool_name": step.tool_name,
                    "required_scope": step.required_scope,
                    "estimated_cost_units": step.estimated_cost_units,
                }
                for step in workflow.steps
            ],
        }
        for workflow in WORKFLOWS.values()
    ]
