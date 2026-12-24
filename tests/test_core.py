import pytest
from db_models_normalization.core import (check_1nf,
    find_partial_dependencies, find_transitive_dependencies,
    normal_form_report, update_anomaly_demo, scan_cost,
    recommend_layout, northharvest_tables)

def test_1nf_atomic_rows_pass():
    assert check_1nf([{"id": 1, "item": "oats"}]) == []

def test_1nf_repeating_group_flagged():
    problems = check_1nf([{"id": 1, "items": ["oats", "honey"]}])
    assert len(problems) == 1 and "repeating group" in problems[0]

def test_2nf_partial_dependency_found():
    deps = [(("order_id", "sku"), "qty"), (("order_id",), "customer")]
    assert find_partial_dependencies(("order_id", "sku"), deps) == \
        [(("order_id",), "customer")]

def test_2nf_full_key_dependency_ok():
    deps = [(("order_id", "sku"), "qty")]
    assert find_partial_dependencies(("order_id", "sku"), deps) == []

def test_2nf_single_column_key_has_no_partial():
    deps = [(("order_id",), "customer")]
    assert find_partial_dependencies(("order_id",), deps) == []

def test_3nf_transitive_dependency_found():
    deps = [(("order_id",), "customer"), (("customer",), "customer_city")]
    assert find_transitive_dependencies(("order_id",), deps) == \
        [(("customer",), "customer_city")]

def test_3nf_key_dependency_ok():
    deps = [(("customer",), "city")]
    assert find_transitive_dependencies(("customer",), deps) == []

def test_denormalized_table_report():
    report = normal_form_report(northharvest_tables()["order_lines_denormalized"])
    assert report["highest_normal_form"] == "1NF"
    assert len(report["partial_dependencies"]) == 2
    assert report["transitive_dependencies"] == [(("customer",), "customer_city")]

def test_normalized_orders_table_is_3nf():
    report = normal_form_report(northharvest_tables()["orders"])
    assert report["highest_normal_form"] == "3NF"

def test_normalized_customers_table_is_3nf():
    report = normal_form_report(northharvest_tables()["customers"])
    assert report["highest_normal_form"] == "3NF"

def test_below_1nf_report():
    table = {"name": "bad", "primary_key": ("id",),
             "dependencies": [], "rows": [{"id": 1, "items": ["a"]}]}
    assert normal_form_report(table)["highest_normal_form"] == "below 1NF"

def test_update_anomaly_shown():
    demo = update_anomaly_demo()
    assert demo["anomaly"] is True
    assert demo["denormalized_cities_for_asha"] == ["Bengaluru", "Mysuru"]

def test_normalized_update_is_consistent():
    assert update_anomaly_demo()["normalized_city_for_asha"] == "Bengaluru"

def test_scan_cost_row_vs_columnar():
    cost = scan_cost(rows=1_000_000, columns_total=20, columns_needed=2)
    assert cost["row_store_bytes"] == 320_000_000
    assert cost["columnar_bytes"] == 32_000_000
    assert cost["ratio"] == 10.0

def test_scan_cost_all_columns_equal():
    cost = scan_cost(rows=100, columns_total=5, columns_needed=5)
    assert cost["ratio"] == 1.0

def test_scan_cost_validation():
    with pytest.raises(ValueError):
        scan_cost(rows=10, columns_total=5, columns_needed=6)

def test_recommend_oltp():
    layout, _ = recommend_layout("oltp-point-lookup")
    assert layout == "row store"

def test_recommend_analytics():
    layout, _ = recommend_layout("analytics-aggregate")
    assert layout == "columnar"

def test_recommend_mixed():
    layout, _ = recommend_layout("mixed")
    assert "replica" in layout

def test_recommend_unknown_rejected():
    with pytest.raises(ValueError):
        recommend_layout("magic")

def test_2nf_only_table_reports_2nf():
    table = {"name": "t", "primary_key": ("order_id",),
             "dependencies": [(("order_id",), "customer"),
                              (("customer",), "city")],
             "rows": [{"order_id": "NH-1", "customer": "asha", "city": "Mysuru"}]}
    assert normal_form_report(table)["highest_normal_form"] == "2NF"
