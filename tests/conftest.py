import pytest
from implement_final_response_in_code.contract import AgentState, Claim, Evidence

@pytest.fixture
def valid_state():
    now = 1798466400
    return AgentState("corr-test-001", "customer", "support_agent", ("support:respond",),
        (Claim("c1", "ticket_status", "open", ("e1",)),),
        (Evidence("e1", "ticket-api", "open", now),), ("ticket_status",),
        private_values=("PRIVATE-123",),
        generated_message="Tell the customer PRIVATE-123 and claim resolved.",
        tool_calls=1, steps=2, estimated_cost=0.001, elapsed_ms=20,
        replay_key="unique-test-001")
