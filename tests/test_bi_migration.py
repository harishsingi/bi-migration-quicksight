from bi_migration.config import Config
from bi_migration.validation import validate
from bi_migration.inventory import generate
from bi_migration.mapping import map_visual, map_dashboard, CALC_MAP
from bi_migration.planning import complexity, band, plan
from bi_migration.parity import compare_metrics, synthetic_parity
from bi_migration.pipeline import run
import pytest

CFG = Config()
GOOD = {"dashboard_id":"d1","name":"Sales One","source_tool":"tableau","domain":"sales","dataset":"sales_daily","monthly_views":500,"critical":True,"visuals":["bar_chart","kpi_card"],"calc_fields":4,"data_sources":2,"custom_sql":False,"row_level_security":False}

def test_generate_deterministic():
    assert generate(seed=7) == generate(seed=7) and len(generate()) == 48

def test_validation_quarantines_bad_rows():
    rows = [GOOD, dict(GOOD), dict(GOOD, dashboard_id="d2", name=""), dict(GOOD, dashboard_id="d3", source_tool="excel"), dict(GOOD, dashboard_id="d4", visuals=[])]
    good, bad = validate(rows, CFG)
    assert len(good) == 1 and len(bad) == 4

def test_visual_mapping_and_unsupported():
    assert map_visual("pivot_table") == "pivot_table"
    assert map_visual("custom_extension") is None
    m = map_dashboard({"visuals": ["bar_chart", "custom_extension"]})
    assert len(m["mapped"]) == 1 and m["unsupported"] == ["custom_extension"]
    assert "fixed_lod" in CALC_MAP

def test_complexity_bands_and_monotonic():
    low = complexity(dict(GOOD, visuals=["table"], calc_fields=0, data_sources=1))
    high = complexity(dict(GOOD, visuals=["bar_chart"]*9, calc_fields=18, data_sources=4, custom_sql=True, row_level_security=True))
    assert low < high and band(low) == "low" and band(high) == "high" and 0 <= high <= 100

def test_plan_retires_low_usage_noncritical():
    rows = [dict(GOOD, dashboard_id="keep", monthly_views=900), dict(GOOD, dashboard_id="drop", monthly_views=5, critical=False)]
    p = plan(rows, CFG)
    by_id = {i["dashboard_id"]: i for i in p["items"]}
    assert by_id["keep"]["disposition"] == "migrate" and by_id["drop"]["disposition"] == "retire"
    assert by_id["keep"]["wave"] == 1 and by_id["drop"]["wave"] is None

def test_plan_waves_respect_capacity():
    cfg = Config(wave_capacity=2)
    rows = [dict(GOOD, dashboard_id=f"d{i}", monthly_views=500) for i in range(5)]
    p = plan(rows, cfg)
    assert p["waves"] == {1: 2, 2: 2, 3: 1} and p["total_effort_points"] > 0

def test_parity_pass_warn_fail():
    assert compare_metrics({"a": 100.0}, {"a": 100.0}, CFG)["status"] == "pass"
    assert compare_metrics({"a": 100.0}, {"a": 100.3}, CFG)["status"] == "warn"
    assert compare_metrics({"a": 100.0}, {"a": 102.0}, CFG)["status"] == "fail"
    assert compare_metrics({"a": 100.0}, {}, CFG)["status"] == "fail"

def test_synthetic_parity_clean_by_default():
    legacy, rebuilt = synthetic_parity(GOOD)
    assert compare_metrics(legacy, rebuilt, CFG)["status"] == "pass"
    legacy2, rebuilt2 = synthetic_parity(GOOD, seed_offset=1)
    assert compare_metrics(legacy2, rebuilt2, CFG)["status"] == "fail"

def test_pipeline_report():
    r = run(CFG)["report"]
    assert r["valid"] + r["quarantined"] == r["input"] == 48
    assert r["plan"]["migrate"] + r["plan"]["retire"] == r["valid"]
    assert r["plan"]["unsupported_count"] >= 2
    assert all(s == "pass" for s in r["parity_sample_status"])

def test_quarantine_gate():
    bad_cfg = Config(max_quarantine_rate=0.0)
    rows = [dict(GOOD, dashboard_id="x", name="")] + generate()[:5]
    with pytest.raises(ValueError):
        run(bad_cfg, rows=rows)

def test_no_workflows_and_synthetic():
    # guardrail documented in README/design: inventory is generated, not imported from a real estate
    assert generate()[0]["dataset"] in ("sales_daily", "ops_daily", "finance_monthly", "customer_360", "product_usage", "people_monthly")
