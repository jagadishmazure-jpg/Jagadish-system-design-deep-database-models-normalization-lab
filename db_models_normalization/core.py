"""Normalization checks and a row vs columnar scan cost model.

Fictional NorthHarvest tables, in-memory only, standard library only.
"""


def check_1nf(rows):
    """1NF: every cell atomic (no lists/sets/dicts), rows identifiable."""
    problems = []
    for i, row in enumerate(rows):
        for column, value in row.items():
            if isinstance(value, (list, set, dict, tuple)):
                problems.append(
                    f"row {i} column {column!r} holds a repeating group")
    return problems


def find_partial_dependencies(primary_key, dependencies):
    """2NF: a non-key attribute must not depend on part of a composite key.

    dependencies: list of (determinant_tuple, dependent_attribute).
    Returns the offending dependencies.
    """
    key = set(primary_key)
    offenders = []
    for determinant, dependent in dependencies:
        det = set(determinant)
        if det < key and dependent not in key:  # proper subset of the key
            offenders.append((tuple(determinant), dependent))
    return offenders


def find_transitive_dependencies(primary_key, dependencies):
    """3NF: non-key attribute depending on another non-key attribute."""
    key = set(primary_key)
    offenders = []
    for determinant, dependent in dependencies:
        det = set(determinant)
        if dependent in key:
            continue
        if det and not (det & key) and det != key:
            offenders.append((tuple(determinant), dependent))
    return offenders


def normal_form_report(table):
    """table: {name, primary_key, dependencies, rows} -> report dict."""
    partial = find_partial_dependencies(table["primary_key"],
                                        table["dependencies"])
    transitive = find_transitive_dependencies(table["primary_key"],
                                              table["dependencies"])
    first_nf = check_1nf(table.get("rows", []))
    if first_nf:
        highest = "below 1NF"
    elif partial:
        highest = "1NF"
    elif transitive:
        highest = "2NF"
    else:
        highest = "3NF"
    return {"table": table["name"], "highest_normal_form": highest,
            "1nf_problems": first_nf, "partial_dependencies": partial,
            "transitive_dependencies": transitive}


def update_anomaly_demo():
    """Denormalized: customer city repeated on every order row.

    Updating one row and missing another leaves two cities for one
    customer. Normalized: city lives once, so it cannot disagree.
    """
    denormalized = [
        {"order_id": "NH-1", "customer": "asha", "city": "Mysuru"},
        {"order_id": "NH-2", "customer": "asha", "city": "Mysuru"},
        {"order_id": "NH-3", "customer": "ravi", "city": "Hubballi"},
    ]
    denormalized[0]["city"] = "Bengaluru"  # the other row is missed
    cities = {r["city"] for r in denormalized if r["customer"] == "asha"}

    customers = {"asha": {"city": "Mysuru"}, "ravi": {"city": "Hubballi"}}
    customers["asha"]["city"] = "Bengaluru"
    return {"denormalized_cities_for_asha": sorted(cities),
            "anomaly": len(cities) > 1,
            "normalized_city_for_asha": customers["asha"]["city"]}


def scan_cost(rows, columns_total, columns_needed, bytes_per_value=16):
    """Cost model: bytes read to answer a query touching some columns.

    Row store reads whole rows; columnar reads only needed columns
    (before compression, which this simple model does not include).
    """
    if rows < 0 or columns_total < 1 or not 1 <= columns_needed <= columns_total:
        raise ValueError("check rows/columns arguments")
    row_bytes = rows * columns_total * bytes_per_value
    columnar_bytes = rows * columns_needed * bytes_per_value
    return {"row_store_bytes": row_bytes, "columnar_bytes": columnar_bytes,
            "ratio": round(row_bytes / columnar_bytes, 2) if columnar_bytes else 0}


def recommend_layout(workload):
    table = {
        "oltp-point-lookup": ("row store",
                              "fetching whole records by key, many small writes"),
        "analytics-aggregate": ("columnar",
                                "scanning few columns over many rows, compression helps"),
        "mixed": ("row store plus analytics replica",
                  "serve transactions from rows, copy to columnar for reporting"),
    }
    if workload not in table:
        raise ValueError(f"unknown workload: {workload}")
    return table[workload]


def northharvest_tables():
    return {
        "order_lines_denormalized": {
            "name": "order_lines_denormalized",
            "primary_key": ("order_id", "sku"),
            "dependencies": [
                (("order_id", "sku"), "qty"),
                (("order_id",), "customer"),       # partial: order_id only
                (("sku",), "item_name"),           # partial: sku only
                (("customer",), "customer_city"),  # transitive via customer
            ],
            "rows": [{"order_id": "NH-1", "sku": "OATS", "qty": 3,
                      "customer": "asha", "customer_city": "Mysuru",
                      "item_name": "Rolled oats"}],
        },
        "orders": {
            "name": "orders",
            "primary_key": ("order_id",),
            "dependencies": [(("order_id",), "customer")],
            "rows": [{"order_id": "NH-1", "customer": "asha"}],
        },
        "customers": {
            "name": "customers",
            "primary_key": ("customer",),
            "dependencies": [(("customer",), "city")],
            "rows": [{"customer": "asha", "city": "Mysuru"}],
        },
    }
