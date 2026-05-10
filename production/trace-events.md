# Trace Events

Trace events record each workflow step decision:

- subject id
- workflow id
- step id
- tool name
- scope result
- budget result
- queue state
- outcome
- reason
- metadata

Generate local fixtures with:

```bash
python scripts/generate_trace_fixtures.py
```
