"""Ground claims only in fresh, independent, verified evidence."""
from .contract import AgentState

def verify_claims(state: AgentState, now: int, max_age_seconds: int):
    by_id = {item.evidence_id: item for item in state.evidence}
    accepted, unresolved = [], set(state.unresolved_fields)
    for claim in state.claims:
        linked = [by_id.get(eid) for eid in claim.evidence_ids]
        if not linked or any(item is None for item in linked):
            unresolved.add(claim.field); continue
        if any(not item.verified or not item.independent for item in linked):
            unresolved.add(claim.field); continue
        if any(now - item.observed_at > max_age_seconds for item in linked):
            unresolved.add(claim.field); continue
        if any(item.value.strip() != claim.value.strip() for item in linked):
            unresolved.add(claim.field); continue
        accepted.append((claim, linked))
    accepted_fields = {claim.field for claim, _ in accepted}
    unresolved.update(field for field in state.required_fields if field not in accepted_fields)
    return accepted, sorted(unresolved)
