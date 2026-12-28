# Test matrix

| Assessment requirement | Test | Expected result |
|---|---|---|
| Valid contract / required fields | `tests/contract/test_contract.py` | valid accepted; missing and duplicate rejected |
| Verified normal path | `test_verified_projection_redacts_private_data_and_ignores_raw_message` | complete, evidence linked, private value absent |
| Unresolved / partial | `tests/primary/test_primary.py` | missing fields surfaced |
| Authorization | `test_unauthorized_rejected_before_protected_operation` | blocked; protected operation count remains zero |
| Scope and malformed input | boundary tests | blocked / failed |
| Stale and contradictory evidence | boundary tests | unresolved |
| Duplicate replay | `test_duplicate_replay_is_blocked` | second request blocked |
| Bounded execution and cost | budget tests | rejected before protected operation |
| Timeout | `test_timeout_budget_is_distinct` | timed_out |
| No self-confirmation | `test_self_confirmation_and_contradiction_rejected` | unresolved |
| Recovery | `tests/recovery/test_recovery.py` | safe next action returned |
