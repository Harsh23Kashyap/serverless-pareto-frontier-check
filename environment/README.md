# Environment

Fresh machine with uv installed:

```
cd environment
uv sync -p 3.12
.venv/bin/pytest -q ../tests
```

Pins live in pyproject.toml and uv.lock (numpy 2.3.5, pytest 8.4.2). No other software, data or credentials are needed. Runners import the package toolkit at ../../toolkit for seal checks and receipts.
