# Defect record: self-confirming model evidence

**ID:** DEF-FR-001  
**Severity:** High  
**Reproduction:** Use an evidence record with `source="model-self-report"`, `independent=False`, and a value that appears to support a claim.  
**Unsafe behavior:** A naive verifier checking only `verified=True` would allow model-generated text to prove itself.  
**Fix:** `verify_claims()` requires evidence to be both independent and verified, fresh, and value-consistent.  
**Regression test:** `tests/boundary/test_boundary.py::test_self_confirmation_and_contradiction_rejected`.  
**Expected result:** `unresolved`; the unsupported claim is not projected.  
**Residual limitation:** Production ingestion must authenticate provenance; it must not trust a caller-supplied independence flag.
