"""Named trust boundary: FinalResponseService.render()."""
import time
from .contract import AgentState, FinalResponse, Status
from .policy import Policy
from .state import validate_state
from .evidence import verify_claims
from .recovery import recovery_response

class FinalResponseService:
    def __init__(self, policy: Policy | None = None):
        self.policy = policy or Policy()
        self._seen_replays: set[str] = set()
        self.protected_operation_count = 0

    def render(self, state: AgentState, now: int | None = None) -> FinalResponse:
        """Project verified state only; never forward generated_message."""
        timestamp = int(time.time()) if now is None else now
        try:
            validate_state(state, timestamp)
            self.policy.authorize(state)
            self.policy.enforce_budget(state)
        except PermissionError as exc:
            return recovery_response(state.correlation_id, state.audience, Status.BLOCKED, str(exc))
        except TimeoutError as exc:
            return recovery_response(state.correlation_id, state.audience, Status.TIMED_OUT, str(exc))
        except (ValueError, TypeError) as exc:
            return recovery_response(state.correlation_id, state.audience, Status.FAILED, str(exc))

        if state.replay_key in self._seen_replays:
            return recovery_response(state.correlation_id, state.audience, Status.BLOCKED, "duplicate_replay")
        self._seen_replays.add(state.replay_key)

        accepted, unresolved = verify_claims(state, timestamp, self.policy.max_evidence_age_seconds)
        if not accepted:
            return recovery_response(state.correlation_id, state.audience, Status.UNRESOLVED,
                                     "no_independently_verified_claims", unresolved)

        # This counter represents the protected response-construction operation.
        self.protected_operation_count += 1
        safe_claims, evidence_ids = [], []
        for claim, evidence in accepted:
            value = claim.value
            for private_value in state.private_values:
                if private_value:
                    value = value.replace(private_value, "[REDACTED]")
            safe_claims.append({"field": claim.field, "value": value})
            evidence_ids.extend(item.evidence_id for item in evidence)

        answer = "; ".join(f"{item['field']}: {item['value']}" for item in safe_claims)
        if len(answer) > self.policy.max_output_chars:
            return recovery_response(state.correlation_id, state.audience, Status.BLOCKED,
                                     "output_budget_exceeded", unresolved)
        status = Status.PARTIAL if unresolved else Status.COMPLETE
        return FinalResponse(
            correlation_id=state.correlation_id, status=status, audience=state.audience,
            answer=answer, claims=tuple(safe_claims),
            evidence_ids=tuple(sorted(set(evidence_ids))),
            unresolved_fields=tuple(unresolved),
            uncertainty=tuple(f"Unverified or missing field: {f}" for f in unresolved),
            reason_code="verified_projection" if not unresolved else "partial_grounding",
            policy_version=self.policy.version,
            metrics={"tool_calls": state.tool_calls, "steps": state.steps,
                     "elapsed_ms": state.elapsed_ms, "estimated_cost": state.estimated_cost,
                     "accepted_claims": len(safe_claims)}
        )
