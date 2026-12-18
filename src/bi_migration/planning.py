from __future__ import annotations
from .mapping import map_dashboard

def complexity(row) -> int:
    score = 0
    score += min(len(row.get("visuals", [])) * 6, 36)
    score += min(row.get("calc_fields", 0) * 2, 30)
    score += min(row.get("data_sources", 1) * 5, 20)
    if row.get("custom_sql"):
        score += 8
    if row.get("row_level_security"):
        score += 6
    score += len(map_dashboard(row)["unsupported"]) * 15
    return min(score, 100)

def band(score: int) -> str:
    return "low" if score < 35 else ("medium" if score < 65 else "high")

def disposition(row, cfg) -> str:
    if row.get("monthly_views", 0) <= cfg.retire_max_monthly_views and not row.get("critical"):
        return "retire"
    return "migrate"

def plan(rows, cfg):
    items = []
    for r in rows:
        c = complexity(r)
        m = map_dashboard(r)
        items.append({
            "dashboard_id": r["dashboard_id"], "name": r["name"],
            "source_tool": r["source_tool"], "domain": r["domain"],
            "complexity": c, "band": band(c),
            "disposition": disposition(r, cfg),
            "monthly_views": r["monthly_views"],
            "unsupported_visuals": m["unsupported"],
            "effort_points": round(c * cfg.effort_points_per_complexity, 1),
            "needs_dataset_work": bool(r.get("custom_sql") or r.get("row_level_security")),
        })
    migrate = [i for i in items if i["disposition"] == "migrate"]
    # wave order: low band first, then highest usage first within a wave fill
    migrate.sort(key=lambda i: ({"low":0,"medium":1,"high":2}[i["band"]], -i["monthly_views"]))
    for idx, item in enumerate(migrate):
        item["wave"] = idx // max(cfg.wave_capacity, 1) + 1
    for item in items:
        item.setdefault("wave", None)
    waves = {}
    for i in migrate:
        waves[i["wave"]] = waves.get(i["wave"], 0) + 1
    return {
        "total": len(items), "migrate": len(migrate),
        "retire": len(items) - len(migrate), "waves": waves,
        "total_effort_points": round(sum(i["effort_points"] for i in migrate), 1),
        "unsupported_count": sum(len(i["unsupported_visuals"]) for i in items),
        "items": items,
    }
