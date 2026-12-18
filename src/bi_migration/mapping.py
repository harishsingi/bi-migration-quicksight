from __future__ import annotations

VISUAL_MAP = {
    "bar_chart": "bar_chart",
    "line_chart": "line_chart",
    "kpi_card": "kpi",
    "pivot_table": "pivot_table",
    "scatter": "scatter_plot",
    "gauge": "gauge",
    "map": "filled_map",
    "table": "table",
    "custom_extension": None,
    "set_action": None,
}

CALC_MAP = {
    "fixed_lod": "aggregate with a grouped calculation in the dataset or analysis",
    "table_calc": "table calculation in the target visual",
    "parameter": "analysis parameter with a control",
    "basic": "calculated field in the dataset",
}

def map_visual(v: str):
    return VISUAL_MAP.get(v)

def map_dashboard(row):
    mapped, unsupported = [], []
    for v in row.get("visuals", []):
        target = map_visual(v)
        if target is None:
            unsupported.append(v)
        else:
            mapped.append({"source": v, "target": target})
    return {"mapped": mapped, "unsupported": unsupported}
