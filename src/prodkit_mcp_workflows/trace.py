from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from uuid import uuid4


@dataclass(frozen=True)
class TraceEvent:
    request_id: str
    timestamp: str
    subject_id: str | None
    workflow_id: str
    step_id: str
    tool_name: str
    scope_result: str
    budget_result: str
    queue_state: str
    outcome: str
    reason: str
    metadata: dict[str, str] = field(default_factory=dict)


class TraceRecorder:
    def __init__(self) -> None:
        self.events: list[TraceEvent] = []

    def record(
        self,
        *,
        subject_id: str | None,
        workflow_id: str,
        step_id: str,
        tool_name: str,
        scope_result: str = "not_checked",
        budget_result: str = "not_checked",
        queue_state: str = "unknown",
        outcome: str,
        reason: str,
        metadata: dict[str, str] | None = None,
    ) -> TraceEvent:
        event = TraceEvent(
            request_id=str(uuid4()),
            timestamp=datetime.now(UTC).isoformat(),
            subject_id=subject_id,
            workflow_id=workflow_id,
            step_id=step_id,
            tool_name=tool_name,
            scope_result=scope_result,
            budget_result=budget_result,
            queue_state=queue_state,
            outcome=outcome,
            reason=reason,
            metadata=metadata or {},
        )
        self.events.append(event)
        return event

    def as_dicts(self) -> list[dict[str, object]]:
        return [asdict(event) for event in self.events]
