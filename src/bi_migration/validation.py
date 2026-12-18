from __future__ import annotations

def validate(rows, cfg):
    good, bad, seen = [], [], set()
    for r in rows:
        reasons = []
        rid = r.get("dashboard_id")
        if not rid:
            reasons.append("missing_dashboard_id")
        elif rid in seen:
            reasons.append("duplicate_dashboard_id")
        if rid:
            seen.add(rid)
        if not r.get("name"):
            reasons.append("missing_name")
        if r.get("source_tool") not in cfg.source_tools:
            reasons.append("unknown_source_tool")
        if not isinstance(r.get("monthly_views"), (int, float)) or r.get("monthly_views", -1) < 0:
            reasons.append("invalid_monthly_views")
        if not isinstance(r.get("visuals"), (list,)) or len(r.get("visuals") or []) == 0:
            reasons.append("no_visuals")
        if not isinstance(r.get("calc_fields"), (int,)) or r.get("calc_fields", -1) < 0:
            reasons.append("invalid_calc_fields")
        if not r.get("dataset"):
            reasons.append("missing_dataset")
        (bad if reasons else good).append((r, reasons) if reasons else r)
    # normalise bad to dicts with reasons
    quarantined = [{"row": r, "reasons": reasons} for r, reasons in bad]
    return good, quarantined
