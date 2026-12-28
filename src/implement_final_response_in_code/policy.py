"""Application-enforced authorization and resource budgets."""
from dataclasses import dataclass
from .contract import AgentState

@dataclass(frozen=True)
class Policy:
    allowed_roles: tuple[str, ...] = ("support_agent", "support_supervisor")
    allowed_audiences: tuple[str, ...] = ("customer", "internal_support")
    required_scope: str = "support:respond"
    max_tool_calls: int = 5
    max_steps: int = 12
    max_output_chars: int = 1200
    max_cost: float = 0.05
    max_elapsed_ms: int = 2000
    max_evidence_age_seconds: int = 300
    version: str = "1.0"

    def authorize(self, state: AgentState) -> None:
        if state.role not in self.allowed_roles:
            raise PermissionError("role_not_allowed")
        if state.audience not in self.allowed_audiences:
            raise PermissionError("audience_not_allowed")
        if self.required_scope not in state.scope:
            raise PermissionError("scope_missing")

    def enforce_budget(self, state: AgentState) -> None:
        if state.tool_calls > self.max_tool_calls or state.steps > self.max_steps:
            raise ValueError("execution_budget_exceeded")
        if state.estimated_cost > self.max_cost:
            raise ValueError("cost_budget_exceeded")
        if state.elapsed_ms > self.max_elapsed_ms:
            raise TimeoutError("execution_time_budget_exceeded")
