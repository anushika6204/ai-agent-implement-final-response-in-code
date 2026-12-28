# Critical architecture review

## Unsafe design rejected
Returning a model-generated paragraph and appending tool IDs is tempting but unsafe: citations do not prove sentence-level entailment, and raw text can include prompt injection or private data. `render()` ignores `generated_message`.

## Trade-off
Exact value matching is conservative and can create false negatives for paraphrases. It is preferable here to an unverified semantic match that could create false confidence.

## Implemented improvement
Independent-evidence enforcement prevents self-confirmation. Replay-key rejection prevents duplicate processing. Both have regression tests.

## Assumptions and residual risk
The adapter is trusted to identify authoritative sources and timestamps. Private values must be known to the redaction layer. The in-memory replay set is not durable or distributed. Literal redaction can miss transformed secrets. Counters are checked at finalization; a production orchestrator must enforce budgets during execution. This is an assessment implementation, not a production security boundary.

## Walkthrough
`contract.py` separates claims from evidence; `state.py` validates input; `policy.py` authorizes and caps resources; `evidence.py` grounds claims; `core.py` is the trust boundary; `recovery.py` emits safe next actions. The tests show successful projection, abstention, denial, replay rejection, timeout, and privacy behavior.
