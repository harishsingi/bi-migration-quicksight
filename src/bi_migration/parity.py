from __future__ import annotations

def compare_metrics(legacy: dict, rebuilt: dict, cfg):
    """Compare {metric: value} totals between legacy and rebuilt dashboards."""
    checks = []
    for metric in sorted(set(legacy) | set(rebuilt)):
        if metric not in legacy or metric not in rebuilt:
            checks.append({"metric": metric, "status": "fail", "diff_pct": None,
                           "reason": "missing_on_one_side"})
            continue
        lv, rv = float(legacy[metric]), float(rebuilt[metric])
        if lv == 0:
            diff = 0.0 if rv == 0 else float("inf")
        else:
            diff = abs(rv - lv) / abs(lv) * 100.0
        status = "pass" if diff <= cfg.parity_warn_pct else ("warn" if diff <= cfg.parity_tolerance_pct else "fail")
        checks.append({"metric": metric, "legacy": lv, "rebuilt": rv,
                       "diff_pct": round(diff, 4) if diff != float("inf") else None, "status": status})
    overall = "fail" if any(c["status"] == "fail" for c in checks) else ("warn" if any(c["status"] == "warn" for c in checks) else "pass")
    return {"status": overall, "checks": checks}

def synthetic_parity(row, seed_offset: int = 0):
    """Deterministic synthetic legacy totals and a rebuilt copy with a small drift on one metric."""
    base = 1000 + (hash(row["dashboard_id"]) % 5000)
    legacy = {"row_count": base, "total_amount": round(base * 12.5, 2), "distinct_customers": base // 3}
    rebuilt = dict(legacy)
    if seed_offset:
        rebuilt["total_amount"] = round(legacy["total_amount"] * 1.02, 2)  # 2% drift -> fail at 0.5% tolerance
    return legacy, rebuilt
