"""Small browser UI and HTTP API for the verified response service."""
from __future__ import annotations

import json
import uuid
from dataclasses import asdict
from enum import Enum
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template_string, request

from .contract import AgentState, Claim, Evidence
from .core import FinalResponseService

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_PATH = ROOT / "examples" / "implement_final_response_in_code.json"

app = Flask(__name__)
service = FinalResponseService()

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Verified Response Studio</title>
<style>
:root{color-scheme:dark;--bg:#0b1020;--panel:#141d32;--line:#293650;--muted:#a8b5ca;--ink:#f4f7fb;--accent:#83b7ff;--green:#8ee0b1}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 85% 0,#1b3152 0,transparent 34%),var(--bg);color:var(--ink);font:15px/1.6 Inter,Segoe UI,Arial,sans-serif}
main{max-width:1100px;margin:auto;padding:36px 22px 70px}.top{display:flex;justify-content:space-between;gap:18px;align-items:center;flex-wrap:wrap}
.eyebrow{color:var(--accent);font-size:12px;letter-spacing:.16em;text-transform:uppercase;font-weight:700}
h1{font-size:clamp(30px,5vw,48px);line-height:1.08;margin:10px 0}p{color:var(--muted)}
.pill{border:1px solid #35614d;color:var(--green);border-radius:99px;padding:7px 12px;font-size:12px}
.tabs{display:flex;gap:8px;margin:28px 0 18px;flex-wrap:wrap}.tab,button{border:1px solid var(--line);background:#19243b;color:var(--ink);padding:10px 15px;border-radius:10px;cursor:pointer}.tab.active,button.primary{background:#244b7d;border-color:#477ab8}
.grid{display:grid;grid-template-columns:1.2fr .8fr;gap:16px}.panel{background:linear-gradient(160deg,#17233a,#111a2c);border:1px solid var(--line);border-radius:18px;padding:22px;min-width:0}
h2{font-size:19px;margin:0 0 8px}.muted{color:var(--muted)}.metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:16px}
.metric{background:#0e1729;border:1px solid var(--line);padding:13px;border-radius:12px}.metric b{display:block;font-size:23px}.metric span{font-size:12px;color:var(--muted)}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#091221;border:1px solid var(--line);padding:15px;border-radius:12px;color:#cce0ff;min-height:100px}
.status{font-weight:700;color:var(--green)}.actions{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:16px}
.section{display:none}.section.active{display:block}.list{padding-left:20px;color:var(--muted)}.list li{margin:8px 0}
footer{margin-top:24px;color:#8493aa;font-size:12px}@media(max-width:760px){.grid{grid-template-columns:1fr}.metrics{grid-template-columns:1fr 1fr}}
</style></head><body><main>
<div class="top"><div><div class="eyebrow">AI agent engineering · assessment demo</div><h1>Verified Response Studio</h1><p>A final answer is a verified product boundary—not raw model output.</p></div><span class="pill">● Deterministic demo environment</span></div>
<nav class="tabs"><button class="tab active" data-tab="demo">Live demo</button><button class="tab" data-tab="architecture">Architecture</button><button class="tab" data-tab="api">API & status</button></nav>
<section id="demo" class="section active"><div class="grid">
<div class="panel"><h2>Run a verified response</h2><p>Execute a synthetic support scenario. The response is assembled only from verified evidence records.</p><div class="actions"><button class="primary" id="run">Run verification</button><span id="hint" class="muted">Ready to execute</span></div><div class="metrics"><div class="metric"><b id="claimCount">—</b><span>Accepted claims</span></div><div class="metric"><b id="evidenceCount">—</b><span>Evidence records</span></div><div class="metric"><b id="elapsed">—</b><span>Elapsed ms</span></div></div></div>
<div class="panel"><h2>Final response</h2><div id="status" class="status">Waiting for run</div><pre id="answer">Select “Run verification” to generate the grounded response.</pre><p id="evidence" class="muted">Evidence IDs will appear here.</p></div>
</div></section>
<section id="architecture" class="section"><div class="grid"><div class="panel"><h2>Trust boundary</h2><p><b>FinalResponseService.render()</b> validates the state, authorizes role and audience, enforces budgets, rejects replay, verifies evidence, redacts private values, and constructs the final response.</p><ol class="list"><li>Tool result becomes an evidence record.</li><li>Claim proposals remain separate from evidence.</li><li>Only fresh, verified, independent evidence can ground a claim.</li><li>Private literals are redacted before output.</li><li>Explicit terminal statuses describe incomplete or blocked work.</li></ol></div><div class="panel"><h2>Safety invariants</h2><ul class="list"><li>No unsupported assertion</li><li>No authorization bypass</li><li>No private-value leakage</li><li>No model self-confirmation</li><li>Bounded execution and output</li><li>Replay protection per service instance</li></ul></div></div></section>
<section id="api" class="section"><div class="grid"><div class="panel"><h2>HTTP endpoints</h2><p><code>GET /health</code> — liveness check</p><p><code>GET /api/demo</code> — run the bundled safe scenario</p><p><code>POST /api/render</code> — render a caller-supplied AgentState JSON payload</p><p class="muted">The API is a demonstration surface. Add authenticated identity and durable replay storage before production use.</p></div><div class="panel"><h2>Project quality</h2><p>Core contract and boundary tests are retained. The web layer includes dedicated endpoint tests.</p><p class="status">Python 3.11+ · Python 3.13 supported</p><p class="muted">No external database or API credentials required.</p></div></div></section>
<footer>Reference implementation · Synthetic data only · Not connected to a real support system</footer>
</main><script>
const $=id=>document.getElementById(id);
document.querySelectorAll('[data-tab]').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));document.querySelectorAll('.section').forEach(x=>x.classList.remove('active'));b.classList.add('active');$(b.dataset.tab).classList.add('active')}));
$('run').addEventListener('click',async()=>{const btn=$('run');btn.disabled=true;$('hint').textContent='Verifying claims and evidence…';try{const r=await fetch('/api/demo');const d=await r.json();if(!r.ok)throw new Error(d.error||'Request failed');$('status').textContent='STATUS · '+d.status.toUpperCase();$('answer').textContent=d.answer||d.reason_code;$('evidence').textContent='Evidence IDs: '+(d.evidence_ids||[]).join(', ');$('claimCount').textContent=d.metrics?.accepted_claims??0;$('evidenceCount').textContent=(d.evidence_ids||[]).length;$('elapsed').textContent=d.metrics?.elapsed_ms??'—';$('hint').textContent='Verification completed';}catch(e){$('hint').textContent='Error: '+e.message;}finally{btn.disabled=false;}});
</script></body></html>"""


def _load_state(payload: dict[str, Any], *, fresh_replay: bool = False) -> AgentState:
    return AgentState(
        correlation_id=str(payload["correlation_id"]),
        audience=str(payload["audience"]),
        role=str(payload["role"]),
        scope=tuple(payload.get("scope", [])),
        claims=tuple(Claim(c["claim_id"], c["field"], c["value"], tuple(c["evidence_ids"])) for c in payload.get("claims", [])),
        evidence=tuple(Evidence(**e) for e in payload.get("evidence", [])),
        required_fields=tuple(payload.get("required_fields", [])),
        unresolved_fields=tuple(payload.get("unresolved_fields", [])),
        private_values=tuple(payload.get("private_values", [])),
        generated_message=str(payload.get("generated_message", "")),
        tool_calls=int(payload.get("tool_calls", 0)),
        steps=int(payload.get("steps", 0)),
        estimated_cost=float(payload.get("estimated_cost", 0)),
        elapsed_ms=int(payload.get("elapsed_ms", 0)),
        state_version=int(payload.get("state_version", 1)),
        replay_key=str(uuid.uuid4()) if fresh_replay else str(payload["replay_key"]),
    )


def _response_dict(result: Any) -> dict[str, Any]:
    data = asdict(result)
    data["status"] = result.status.value if isinstance(result.status, Enum) else str(result.status)
    return data


@app.get("/")
def index():
    return render_template_string(PAGE)


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "verified-response-studio"})


@app.get("/api/demo")
def demo():
    try:
        payload = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
        state = _load_state(payload, fresh_replay=True)
        result = service.render(state, now=payload["evidence"][0]["observed_at"])
        return jsonify(_response_dict(result))
    except Exception as exc:
        app.logger.exception("Demo execution failed")
        return jsonify({"error": "demo_execution_failed", "detail": str(exc)}), 500


@app.post("/api/render")
def render_response():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "invalid_json_object"}), 400
    try:
        state = _load_state(payload)
        result = service.render(state)
        return jsonify(_response_dict(result))
    except (KeyError, TypeError, ValueError) as exc:
        return jsonify({"error": "invalid_agent_state", "detail": str(exc)}), 400


def main():
    app.run(host="0.0.0.0", port=8000, debug=False)


if __name__ == "__main__":
    main()
