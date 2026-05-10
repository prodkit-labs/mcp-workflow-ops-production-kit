from __future__ import annotations

from dataclasses import dataclass
from itertools import count


class QueueError(Exception):
    """Raised when a workflow run cannot be found."""


@dataclass
class QueueItem:
    run_id: str
    workflow_id: str
    subject_id: str
    state: str = "queued"


class InMemoryWorkflowQueue:
    def __init__(self) -> None:
        self._counter = count(1)
        self._items: dict[str, QueueItem] = {}

    def enqueue(self, workflow_id: str, subject_id: str) -> QueueItem:
        run_id = f"run_{next(self._counter)}"
        item = QueueItem(run_id=run_id, workflow_id=workflow_id, subject_id=subject_id)
        self._items[run_id] = item
        return item

    def set_state(self, run_id: str, state: str) -> QueueItem:
        item = self._items[run_id]
        item.state = state
        return item

    def get(self, run_id: str) -> QueueItem:
        try:
            return self._items[run_id]
        except KeyError as exc:
            raise QueueError("run_not_found") from exc
