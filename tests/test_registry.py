from prodkit_mcp_workflows.registry import get_workflow, list_workflows


def test_lists_workflow_metadata() -> None:
    workflows = list_workflows()

    assert workflows[0]["workflow_id"] == "research_brief"
    assert workflows[0]["steps"][0]["required_scope"] == "docs:search"


def test_get_workflow() -> None:
    workflow = get_workflow("incident_review")

    assert workflow.steps[0].tool_name == "read_trace_fixture"
