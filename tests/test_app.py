from fastapi.testclient import TestClient

from prodkit_mcp_workflows.app import create_app


def test_fastapi_workflow_replay_path() -> None:
    client = TestClient(create_app())

    assert client.get("/healthz").json() == {"status": "ok"}
    assert client.get("/workflows").json()["workflows"][0]["workflow_id"] == "research_brief"

    token = client.post(
        "/demo/token",
        json={"subject_id": "developer", "scopes": ["docs:search", "summary:write"]},
    ).json()["access_token"]
    response = client.post(
        "/workflows/research_brief/replay",
        headers={"authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["queue_state"] == "succeeded"
    assert client.get(f"/runs/{body['run_id']}").json()["queue_state"] == "succeeded"
