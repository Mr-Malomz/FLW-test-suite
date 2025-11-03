# FLW Test Suite

Minimal Python project scaffold for Flutterwave-related testing and utilities.

## Quickstart

- Create a virtual environment and install in editable mode:

  ```bash
  python -m venv .venv
  source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
  pip install -e .[dev]
  ```

- Run the CLI:

  ```bash
  python -m flw_test_suite
  # or
  flw-test-suite
  ```

- Run tests:

  ```bash
  pytest
  ```

## Project layout

```
FLW-test-suite/
├── config/
│   ├── environments.yml       # Base URLs + API keys per environment
│   └── endpoints.yml          # List of API endpoints to test
├── core/
│   ├── __init__.py
│   ├── client.py              # Handles requests to each environment
│   ├── comparator.py          # DeepDiff-based comparison logic
│   ├── normalizer.py          # Cleans volatile fields
│   └── reporter.py            # Outputs readable diff reports
├── tests/
│   └── test_env_consistency.py  # Pytest entry point
├── reports/
│   └── drift_report.json      # Generated diffs
├── requirements.txt
└── README.md

```

