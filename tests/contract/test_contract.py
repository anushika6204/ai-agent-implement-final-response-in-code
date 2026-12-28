from dataclasses import replace
import pytest
from implement_final_response_in_code.state import validate_state

def test_valid_contract(valid_state):
    validate_state(valid_state, 1798466400)

@pytest.mark.parametrize("field", ["correlation_id", "audience", "role"])
def test_required_identity_fields(valid_state, field):
    with pytest.raises(ValueError):
        validate_state(replace(valid_state, **{field: ""}), 1798466400)

def test_duplicate_claim_ids_rejected(valid_state):
    from implement_final_response_in_code.contract import Claim
    with pytest.raises(ValueError, match="duplicate_claim_id"):
        validate_state(replace(valid_state, claims=valid_state.claims + (Claim("c1","other","v",("e1",)),)), 1798466400)
