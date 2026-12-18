from __future__ import annotations
from .validation import validate
from .planning import plan
from .parity import compare_metrics, synthetic_parity
from .inventory import generate

def run(cfg, rows=None):
    rows = generate() if rows is None else rows
    good, quarantined = validate(rows, cfg)
    rate = (len(quarantined) / len(rows)) if rows else 0.0
    if rate > cfg.max_quarantine_rate:
        raise ValueError(f"quarantine rate {rate:.2%} exceeds gate {cfg.max_quarantine_rate:.2%}")
    migration_plan = plan(good, cfg)
    parity_results = []
    for r in good[:5]:
        legacy, rebuilt = synthetic_parity(r)
        parity_results.append({"dashboard_id": r["dashboard_id"], **compare_metrics(legacy, rebuilt, cfg)})
    return {"report": {
        "input": len(rows), "valid": len(good), "quarantined": len(quarantined),
        "quarantine_reasons": [q["reasons"] for q in quarantined],
        "plan": {k: v for k, v in migration_plan.items() if k != "items"},
        "parity_sample_status": [p["status"] for p in parity_results],
    }, "plan": migration_plan, "parity": parity_results, "quarantined": quarantined}
