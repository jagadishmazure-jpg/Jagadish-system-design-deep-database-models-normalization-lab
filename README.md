# Jagadish-system-design-deep-database-models-normalization-lab

By Aventure Cloud

## Database Models and Normalization

Normalization checks on fictional NorthHarvest order tables (1NF repeating groups, 2NF partial dependencies, 3NF transitive dependencies), an update-anomaly demonstration, and a row-store versus columnar scan cost model.

All data is fictional (NorthHarvest) and offline. Standard library only;
no keys, no live services.

## Run it

```bash
python3 scripts/demo.py
python3 scripts/eval_gate.py
uv run --with pytest python -m pytest -q
```

The demo prints the real behaviour of the code. The evaluation gate checks
that behaviour and prints PASS only when every check holds.

## Layout

- `db_models_normalization/core.py` — the implementation
- `tests/test_core.py` — the test suite
- `scripts/demo.py` — runnable demonstration
- `scripts/eval_gate.py` — evaluation gate

## Honest limits

A teaching model over in-memory dictionaries. Dependency checks use the declared keys and dependencies you pass in; no real database is queried and the scan costs are a simple arithmetic model, not engine benchmarks.
