"""Typed contracts: proposals are distinct from independently verified evidence."""
from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping, Tuple

class Status(str, Enum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    UNRESOLVED = "unresolved"
    BLOCKED = "blocked"
    FAILED = "failed"
    TIMED_OUT = "timed_out"

@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    source: str
    value: str
    observed_at: int
    independent: bool = True
    verified: bool = True

@dataclass(frozen=True)
class Claim:
    claim_id: str
    field: str
    value: str
    evidence_ids: Tuple[str, ...]

@dataclass(frozen=True)
class AgentState:
    correlation_id: str
    audience: str
    role: str
    scope: Tuple[str, ...]
    claims: Tuple[Claim, ...]
    evidence: Tuple[Evidence, ...]
    required_fields: Tuple[str, ...]
    unresolved_fields: Tuple[str, ...] = ()
    private_values: Tuple[str, ...] = ()
    generated_message: str = ""
    tool_calls: int = 0
    steps: int = 0
    estimated_cost: float = 0.0
    elapsed_ms: int = 0
    state_version: int = 1
    replay_key: str = ""

@dataclass(frozen=True)
class FinalResponse:
    correlation_id: str
    status: Status
    audience: str
    answer: str
    claims: Tuple[Mapping[str, str], ...] = ()
    evidence_ids: Tuple[str, ...] = ()
    unresolved_fields: Tuple[str, ...] = ()
    uncertainty: Tuple[str, ...] = ()
    reason_code: str = ""
    policy_version: str = "1.0"
    metrics: Mapping[str, int | float] = field(default_factory=dict)
