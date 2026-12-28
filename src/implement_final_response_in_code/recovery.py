"""Safe next actions for non-success outcomes."""
from .contract import FinalResponse, Status

def recovery_response(correlation_id: str, audience: str, status: Status,
                      reason: str, unresolved=()) -> FinalResponse:
    actions = {
        Status.BLOCKED: "Ask an authorized support operator to review access or replay status.",
        Status.UNRESOLVED: "Collect or refresh the missing evidence before responding.",
        Status.TIMED_OUT: "Reduce bounded work and retry once, or escalate.",
        Status.FAILED: "Quarantine the state and inspect the redacted trace.",
        Status.PARTIAL: "Disclose incomplete fields and request review.",
    }
    return FinalResponse(correlation_id, status, audience, actions.get(status, "Review result."),
                         unresolved_fields=tuple(unresolved),
                         uncertainty=("No unsupported claim is presented as fact.",),
                         reason_code=reason)
