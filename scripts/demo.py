import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from db_models_normalization.core import northharvest_tables, normal_form_report, update_anomaly_demo, scan_cost, recommend_layout
for table in northharvest_tables().values():
    r = normal_form_report(table)
    print(f"{r['table']:28s} highest={r['highest_normal_form']} partial={r['partial_dependencies']} transitive={r['transitive_dependencies']}")
demo = update_anomaly_demo()
print(f"update anomaly: denormalized cities for asha={demo['denormalized_cities_for_asha']} anomaly={demo['anomaly']}; normalized city={demo['normalized_city_for_asha']}")
cost = scan_cost(rows=1_000_000, columns_total=20, columns_needed=2)
print(f"scan 1M rows, 2 of 20 columns: row_store={cost['row_store_bytes']:,}B columnar={cost['columnar_bytes']:,}B ratio={cost['ratio']}x")
for workload in ("oltp-point-lookup", "analytics-aggregate", "mixed"):
    layout, why = recommend_layout(workload)
    print(f"{workload:22s} -> {layout}: {why}")
print("Note: teaching model over in-memory data; no database queried.")
