import json
from pathlib import Path
from dataclasses import asdict
from .contract import AgentState, Claim, Evidence
from .core import FinalResponseService

def main():
    path = Path(__file__).resolve().parents[2] / "examples" / "implement_final_response_in_code.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    state = AgentState(
        correlation_id=raw["correlation_id"], audience=raw["audience"], role=raw["role"],
        scope=tuple(raw["scope"]),
        claims=tuple(Claim(c["claim_id"], c["field"], c["value"], tuple(c["evidence_ids"])) for c in raw["claims"]),
        evidence=tuple(Evidence(**e) for e in raw["evidence"]),
        required_fields=tuple(raw["required_fields"]), private_values=tuple(raw["private_values"]),
        generated_message=raw["generated_message"], tool_calls=raw["tool_calls"],
        steps=raw["steps"], estimated_cost=raw["estimated_cost"], elapsed_ms=raw["elapsed_ms"],
        state_version=raw["state_version"], replay_key=raw["replay_key"])
    result = FinalResponseService().render(state, now=raw["evidence"][0]["observed_at"])
    output = {"correlation_id": result.correlation_id, "status": result.status.value,
              "answer": result.answer, "evidence_ids": result.evidence_ids,
              "unresolved_fields": result.unresolved_fields, "metrics": result.metrics}
    print(json.dumps(output, indent=2))
    trace_path = path.parents[1] / "traces" / "demo_trace.json"
    trace_path.write_text(json.dumps(output, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
