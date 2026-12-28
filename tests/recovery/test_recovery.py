from dataclasses import replace
from implement_final_response_in_code.core import FinalResponseService
from implement_final_response_in_code.contract import Status

NOW = 1798466400

def test_blocked_has_safe_next_action(valid_state):
    result = FinalResponseService().render(replace(valid_state, scope=()), NOW)
    assert result.status == Status.BLOCKED
    assert "authorized" in result.answer.lower()

def test_unresolved_has_safe_next_action(valid_state):
    result = FinalResponseService().render(replace(valid_state, claims=()), NOW)
    assert result.status == Status.UNRESOLVED
    assert "evidence" in result.answer.lower()

def test_negative_metrics_fail(valid_state):
    assert FinalResponseService().render(replace(valid_state, steps=-1), NOW).status == Status.FAILED
