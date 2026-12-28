# Implement Final Response in Code

A deterministic Python implementation of a verified final-response boundary for a synthetic support agent, now with a browser-based demo and JSON API. Final responses are built from independently verified evidence—not raw model output.

## Live application

After deployment, open the Render service URL. The dashboard provides:
- An interactive verified-response demo.
- A JSON API at `POST /api/render`.
- A health endpoint at `GET /health`.
- Architecture, trust-boundary, and test information.

## Local setup (Python 3.11+; Python 3.13 supported)

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
pytest -v
python -m implement_final_response_in_code.demo
python -m implement_final_response_in_code.web
```

Open http://127.0.0.1:8000.

## API

`POST /api/render` accepts an AgentState JSON object with `claims`, `evidence`, `scope`, `required_fields`, and the other fields represented in `contract.py`. It returns a typed final response. The service intentionally ignores `generated_message` as evidence and never forwards it.

Example:
```powershell
Invoke-RestMethod -Method Get http://127.0.0.1:8000/api/demo
Invoke-RestMethod -Method Get http://127.0.0.1:8000/health
```

## Architecture and trust boundary

`FinalResponseService.render()` in `src/implement_final_response_in_code/core.py` is the trust boundary. It validates state, authorizes role/audience/scope, enforces execution/cost/time budgets, rejects replay, verifies evidence, redacts configured private values, and constructs the final response.

Flow: tool result → evidence record → claim proposal → state validation → authorization/budget → evidence grounding → redaction → response.

`Claim` is a proposal. `Evidence` is a separate observation. A claim is accepted only when linked evidence exists, is verified, independent, fresh, and agrees with the claim value. `generated_message` is never evidence.

## Invariants

1. No unsupported assertion: emitted claims are grounded in independent, verified, fresh evidence.
2. No authorization bypass: response construction follows role, audience, and scope checks.
3. No private-value leakage: configured private values are redacted before output.
4. No self-confirmation: model-generated content cannot prove itself.
5. Bounded execution: tool calls, steps, cost, elapsed time, and output length have limits.
6. Replay safety: a replay key is accepted once per service instance.

## Deployment on Render

The repository includes `render.yaml`. In Render, choose **New + → Blueprint**, connect this GitHub repository, and apply the single web service. No database or secret environment variables are required for this synthetic demo.

## Failure modes and recovery

| Failure | Outcome | Recovery |
|---|---|---|
| Unauthorized role/scope | `blocked` | Correct identity and scope |
| Malformed state/claim | `failed` | Repair producer state |
| Missing/contradictory evidence | `unresolved` | Refresh authoritative evidence |
| Stale evidence | `unresolved` | Refresh source result |
| Duplicate replay | `blocked` | Issue a new idempotency key |
| Budget exceeded | `failed` | Reduce bounded work or escalate |
| Time limit exceeded | `timed_out` | Reduce work or escalate |

## Evidence and tests

- `tests/`: deterministic contract, primary, boundary, recovery, and web tests.
- `traces/demo_trace.json`: redacted structured demo trace.
- `reports/test_matrix.md`: requirements-to-tests mapping.
- `reports/defect_record.md`: self-confirmation defect and regression.
- `reports/architecture_review.md`: critical review.
- `evidence/`: captured test output and measurements.

## Known limitations

This is a deterministic reference implementation, not a production support integration. Exact string matching is conservative. Evidence independence is an adapter assertion and must be authenticated in production. Literal redaction catches configured exact values. Replay protection is in-memory and per process; production needs a durable shared idempotency store. Budgets are checked at finalization; a production orchestrator must enforce them during execution.
