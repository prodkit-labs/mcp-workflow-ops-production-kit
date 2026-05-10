from __future__ import annotations


class BudgetError(Exception):
    """Raised when a workflow would exceed its local tool budget."""


class InMemoryBudgetStore:
    def __init__(self, *, limit: int) -> None:
        self.limit = limit
        self._spent: dict[tuple[str, str], int] = {}

    def consume(self, subject_id: str, workflow_id: str, cost_units: int) -> int:
        key = (subject_id, workflow_id)
        spent = self._spent.get(key, 0)
        if spent + cost_units > self.limit:
            raise BudgetError("tool_budget_exceeded")
        self._spent[key] = spent + cost_units
        return self.limit - self._spent[key]

    def spent_units(self, subject_id: str, workflow_id: str) -> int:
        return self._spent.get((subject_id, workflow_id), 0)
