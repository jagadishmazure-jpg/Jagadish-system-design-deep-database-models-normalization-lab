import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from db_models_normalization.core import northharvest_tables, normal_form_report, update_anomaly_demo, scan_cost
tables = northharvest_tables()
assert normal_form_report(tables["order_lines_denormalized"])["highest_normal_form"] == "1NF"
assert normal_form_report(tables["orders"])["highest_normal_form"] == "3NF"
assert update_anomaly_demo()["anomaly"] is True
assert scan_cost(1_000_000, 20, 2)["ratio"] == 10.0
print("PASS normalization gate: 1NF/2NF/3NF checks, anomaly, scan model verified")
