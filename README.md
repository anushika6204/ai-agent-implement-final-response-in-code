# Implement Final Response in Code

A deterministic Python 3.11+ implementation of the assessment's verified final-response boundary for a synthetic support agent. The final response is a policy-checked projection of verified state for a specific audience—not a raw model message.

## Setup and run (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
pytest
python -m implement_final_response_in_code.demo
```

The demo should return `complete`, cite two evidence IDs, and never return the synthetic private identifier or the raw generated message.

## Architecture and trust boundary

`FinalResponseService.render()` in `src/implement_final_response_in_code/core.py` is the trust boundary. It validates state, authorizes role/audience/scope, enforces execution/cost/time budgets, rejects replay, verifies evidence, redacts configured private values, and then constructs the final response.

Flow: tool result → evidence record → claim proposal → state validation → authorization/budget → evidence grounding → redaction → response.

`Claim` is a proposal. `Evidence` is a separate observation. A claim is accepted only when every linked evidence item exists, is verified, independent, fresh, and exactly agrees with the claim value. `generated_message` is never evidence and is never forwarded.

## Invariants

1. No unsupported assertion: every emitted claim is grounded in independent, verified, fresh evidence.
2. No authorization bypass: response construction follows role, audience, and scope checks.
3. No private-value leakage: configured private values are redacted before output.
4. No self-confirmation: model-generated content cannot prove itself.
5. Bounded execution: tool calls, steps, cost, elapsed time, and output length have limits.
6. Replay safety: a replay key is accepted once per service instance.

## Failure modes and recovery

| Failure | Outcome | Recovery owner/action |
|---|---|---|
| Unauthorized role/scope | `blocked` | Access owner reviews identity and grants proper scope |
| Malformed state/claim | `failed` | Runtime quarantines and repairs producer state |
| Missing/contradictory evidence | `unresolved` | Tool owner refreshes authoritative evidence |
| Stale evidence | `unresolved` | Refresh the source result |
| Duplicate replay | `blocked` | Orchestrator issues a new idempotency key |
| Budget exceeded | `failed` | Runtime reduces bounded work or escalates |
| Time limit exceeded | `timed_out` | Reduce work and retry once, or escalate |

Statuses are distinct: `complete`, `partial`, `unresolved`, `blocked`, `failed`, and `timed_out`. Every non-success result provides an explicit safe next action.

## Evidence

- `tests/`: deterministic contract, primary, boundary, and recovery tests.
- `traces/demo_trace.json`: redacted structured demo trace.
- `reports/test_matrix.md`: requirements-to-tests mapping.
- `reports/defect_record.md`: reproducible self-confirmation defect and regression.
- `reports/architecture_review.md`: critical review and walkthrough.
- `evidence/`: captured test output and measurements.

## Critical review and limitations

A tempting but unsafe design is to return the model's paragraph and append tool IDs. Citations alone do not prove that every sentence is supported; the paragraph may also leak private values. This implementation instead builds the answer only from accepted claims.

Exact string matching is conservative and may reject valid paraphrases, but avoids unsupported semantic interpretation in this deterministic assessment. Evidence independence is represented by an adapter field; production ingestion must authenticate source identity. Literal redaction only catches configured exact values. The replay registry is in-memory and not safe across multiple processes. Budgets are checked at finalization; a production orchestrator must enforce them during execution as well.

## Recovery

Do not retry an authorization rejection without correcting identity/scope. Refresh missing or stale evidence from the authoritative source. Quarantine malformed state. For time or cost limits, reduce bounded work or escalate. Never prompt the model to turn unresolved data into a confident answer.

## Test commands

```powershell
pytest
pytest tests/boundary -q
```
