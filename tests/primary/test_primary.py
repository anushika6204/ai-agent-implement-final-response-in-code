from dataclasses import replace
from implement_final_response_in_code.core import FinalResponseService
from implement_final_response_in_code.contract import Status

NOW = 1798466400

def test_verified_projection_redacts_private_data_and_ignores_raw_message(valid_state):
    service = FinalResponseService()
    result = service.render(valid_state, NOW)
    assert result.status == Status.COMPLETE
    assert "PRIVATE-123" not in result.answer
    assert "Tell the customer" not in result.answer
    assert result.evidence_ids == ("e1",)
    assert service.protected_operation_count == 1

def test_missing_required_field_is_partial(valid_state):
    result = FinalResponseService().render(replace(valid_state, required_fields=("ticket_status","refund_status")), NOW)
    assert result.status == Status.PARTIAL
    assert result.unresolved_fields == ("refund_status",)

def test_no_grounded_claim_is_unresolved(valid_state):
    result = FinalResponseService().render(replace(valid_state, claims=()), NOW)
    assert result.status == Status.UNRESOLVED
