# FLW Test Suite

Minimal Python project scaffold for Flutterwave-related testing and utilities.

## Quickstart

- Create a virtual environment and install dependencies:

  ```bash
  python -m venv .venv
  source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
  pip install -r requirements.txt
  # optional: install package in editable mode
  pip install -e .[dev]
  ```

- Run the CLI:

  ```bash
  python -m flw_test_suite --help
  # or
  flw-test-suite --help
  ```

- Run a drift check (requires valid .env credentials):

  ```bash
  flw-test-suite --environments test staging production
  ```

- Run tests:

  ```bash
  pytest
  ```

## Project layout

```
FLW-test-suite/
├── config/
│   ├── environments.yml
│   └── endpoints.yml
├── flw_test_suite/
│   ├── __init__.py
│   ├── __main__.py
│   └── cli.py
├── core/
│   ├── __init__.py
│   ├── client.py
│   ├── comparator.py
│   ├── normalizer.py
│   ├── reporter.py
│   ├── secrets_loader.py
│   └── validator.py
├── tests/
│   └── test_env_consistency.py
├── reports/
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── pyproject.toml
└── README.md

```
