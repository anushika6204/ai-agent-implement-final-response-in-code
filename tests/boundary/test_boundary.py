from dataclasses import replace
from implement_final_response_in_code.core import FinalResponseService
from implement_final_response_in_code.contract import Status, Evidence, Claim

NOW = 1798466400

def test_unauthorized_rejected_before_protected_operation(valid_state):
    service = FinalResponseService()
    result = service.render(replace(valid_state, role="guest"), NOW)
    assert result.status == Status.BLOCKED
    assert service.protected_operation_count == 0

def test_missing_scope_rejected(valid_state):
    assert FinalResponseService().render(replace(valid_state, scope=()), NOW).status == Status.BLOCKED

def test_malformed_claim_fails_closed(valid_state):
    bad = Claim("c1", "ticket_status", "open", ())
    assert FinalResponseService().render(replace(valid_state, claims=(bad,)), NOW).status == Status.FAILED

def test_stale_evidence_is_unresolved(valid_state):
    old = Evidence("e1", "ticket-api", "open", NOW - 301)
    assert FinalResponseService().render(replace(valid_state, evidence=(old,)), NOW).status == Status.UNRESOLVED

def test_duplicate_replay_is_blocked(valid_state):
    service = FinalResponseService()
    assert service.render(valid_state, NOW).status == Status.COMPLETE
    assert service.render(valid_state, NOW).status == Status.BLOCKED

def test_tool_budget_rejected_before_protected_operation(valid_state):
    service = FinalResponseService()
    result = service.render(replace(valid_state, tool_calls=99), NOW)
    assert result.status == Status.FAILED
    assert service.protected_operation_count == 0

def test_cost_budget_rejected(valid_state):
    assert FinalResponseService().render(replace(valid_state, estimated_cost=1.0), NOW).status == Status.FAILED

def test_timeout_budget_is_distinct(valid_state):
    assert FinalResponseService().render(replace(valid_state, elapsed_ms=3000), NOW).status == Status.TIMED_OUT

def test_self_confirmation_and_contradiction_rejected(valid_state):
    bad = Evidence("e1", "model-self-report", "closed", NOW, independent=False, verified=True)
    assert FinalResponseService().render(replace(valid_state, evidence=(bad,)), NOW).status == Status.UNRESOLVED

def test_future_evidence_timestamp_rejected(valid_state):
    future = Evidence("e1", "ticket-api", "open", NOW + 10)
    assert FinalResponseService().render(replace(valid_state, evidence=(future,)), NOW).status == Status.FAILED
