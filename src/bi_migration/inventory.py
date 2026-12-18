from __future__ import annotations
import random

DOMAINS = ["sales", "operations", "finance", "customer", "product", "people"]
VISUAL_POOL = ["bar_chart", "line_chart", "kpi_card", "pivot_table", "scatter", "gauge", "map", "table"]
DATASETS = {
    "sales": "sales_daily", "operations": "ops_daily", "finance": "finance_monthly",
    "customer": "customer_360", "product": "product_usage", "people": "people_monthly",
}

def generate(seed: int = 42, count: int = 48):
    rng = random.Random(seed)
    rows = []
    for i in range(count):
        domain = DOMAINS[i % len(DOMAINS)]
        tool = "tableau" if i % 3 else "qlik"
        n_visuals = rng.randint(2, 9)
        visuals = [rng.choice(VISUAL_POOL) for _ in range(n_visuals)]
        # a few dashboards carry a hard-to-migrate visual, deterministically
        if i in (7, 23):
            visuals.append("custom_extension")
        rows.append({
            "dashboard_id": f"dash-{i+1:03d}",
            "name": f"{domain.title()} Dashboard {i+1:02d}",
            "source_tool": tool,
            "domain": domain,
            "dataset": DATASETS[domain],
            "monthly_views": rng.choice([5, 15, 40, 120, 300, 800, 1500]),
            "critical": rng.random() < 0.25,
            "visuals": visuals,
            "calc_fields": rng.randint(0, 18),
            "data_sources": rng.randint(1, 4),
            "custom_sql": rng.random() < 0.3,
            "row_level_security": rng.random() < 0.35,
        })
    return rows
