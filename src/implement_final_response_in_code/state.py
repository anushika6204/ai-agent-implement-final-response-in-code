"""Input contract validation."""
from .contract import AgentState

def validate_state(state: AgentState, now: int) -> None:
    if not state.correlation_id or not state.audience or not state.role:
        raise ValueError("required_identity_field_missing")
    if state.state_version != 1:
        raise ValueError("unsupported_state_version")
    if not state.replay_key:
        raise ValueError("replay_key_missing")
    if min(state.tool_calls, state.steps, state.elapsed_ms) < 0 or state.estimated_cost < 0:
        raise ValueError("negative_metric")
    if len({c.claim_id for c in state.claims}) != len(state.claims):
        raise ValueError("duplicate_claim_id")
    if len({e.evidence_id for e in state.evidence}) != len(state.evidence):
        raise ValueError("duplicate_evidence_id")
    for claim in state.claims:
        if not claim.claim_id or not claim.field or not claim.value or not claim.evidence_ids:
            raise ValueError("malformed_claim")
    for item in state.evidence:
        if not item.evidence_id or not item.source or not item.value:
            raise ValueError("malformed_evidence")
        if item.observed_at > now:
            raise ValueError("future_evidence_timestamp")
