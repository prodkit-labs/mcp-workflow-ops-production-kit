# Contributing

Contributions should preserve the local-only quickstart, deterministic fixtures,
and public boundary scan.

Before opening a pull request, run:

```bash
python -m ruff check .
python -m pytest -q
python examples/local-only-demo/demo_client.py
python scripts/generate_trace_fixtures.py
python scripts/scan_public_boundary.py
```
