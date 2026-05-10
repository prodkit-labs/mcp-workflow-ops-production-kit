from prodkit_mcp_workflows.auth import authenticate_local_token, issue_local_token


def test_local_token_round_trip() -> None:
    token = issue_local_token(
        "developer",
        frozenset({"docs:search"}),
        secret="test-secret",
        ttl_seconds=60,
        now=100,
    )

    subject = authenticate_local_token(token, secret="test-secret", now=120)

    assert subject.subject_id == "developer"
    assert subject.scopes == frozenset({"docs:search"})
