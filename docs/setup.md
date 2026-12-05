# Setup Guide


## Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.11+ | `pyproject.toml` `requires-python = ">=3.11"` |
| pip | recent | Used for all install paths |
| Node.js + npm | — | Only for the React UI (`frontend/`). Not required for the Python CLI. Exact version not pinned in repo. |
| Ollama | local install | Only for `--model ollama:*` |
| Anthropic/OpenAI API keys | — | Only for `anthropic:*` / OpenAI adapters |

## Installation

### Production CLI (minimal)

```bash
make install            # python3 -m pip install .
# or
python3 -m pip install .
```

The package installs the console scripts `failure-lab` and `model-failure-lab`
(`pyproject.toml [project.scripts]`). It can also be run as `python3 -m model_failure_lab`.

> ✓ Verified: `model-failure-lab` (0.9.0) is importable and the `demo` command works (see below).

### Development environment

```bash
make install-dev        # python3 -m pip install -e '.[dev]'   (adds pytest + ruff)
```

### Optional extras

```bash
python3 -m pip install '.[anthropic]'   # Anthropic adapter
python3 -m pip install '.[openai]'      # OpenAI adapter
```

### Frontend (React UI)

```bash
npm --prefix frontend install           #
```

## Environment variables

| Variable | Used by | Default | Purpose |
|---|---|---|---|
| `FAILURE_LAB_ARTIFACT_ROOT` | React UI, `scripts/run_react_ui.py` | — | Workspace the operator console reads |
| `TWINE_USERNAME` / `TWINE_PASSWORD` | `make publish` | — | PyPI upload (`__token__` + token) |
| API keys (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) | SDKs inside adapters | — | Live model calls (read by the SDKs, not custom code) |

> The CLI writes relative to the current working directory unless `--root` is passed
> (`storage/layout.py`).

## Build process

```bash
make build              # pip install build && python -m build   -> dist/*.whl, *.tar.gz
make verify-dist        # twine check dist/*
make publish            # twine upload dist/* (requires TWINE_* env)
```

A prebuilt `dist/model_failure_lab-0.1.0-py3-none-any.whl` and `.tar.gz` already exist in `dist/`.

## Running locally

```bash
# Deterministic demo (writes datasets/, runs/, reports/ in the CWD)
python3 -m model_failure_lab demo

# Canonical loop
failure-lab run --dataset reasoning-failures-v1 --model demo
failure-lab report --run <run-id>
failure-lab compare <baseline-run-id> <candidate-run-id>
failure-lab harvest --comparison <comparison-id> --delta regression \
  --out datasets/harvested/regression-pack.json
failure-lab dataset promote datasets/harvested/regression-pack.json \
  --dataset-id reasoning-regressions-v1

# Inspect bundled datasets
python3 -m model_failure_lab datasets list

# Build/validate the derived query index
failure-lab index rebuild
failure-lab index validate
```

> ✓ Verified `demo` output: dataset `demo-failure-cases-v1`, 4 cases classified, 75% failure rate,
> artifacts written under `datasets/`, `runs/<id>/`, `reports/<id>/`.

> **Tip:** run these from a scratch directory (not the repo root) to avoid creating `runs/`,
> `reports/`, `.failure_lab/` inside the checkout. These paths are gitignored but accumulate locally.
> `make clean` removes them.

### React UI

```bash
export FAILURE_LAB_ARTIFACT_ROOT=/path/to/workspace
npm --prefix frontend run dev        # or: python3 scripts/run_react_ui.py
```

## Running tests

```bash
make lint               # python3 -m ruff check src tests
make test               # full suite
make test-fast          # smoke + governance subset
```

Run a single test:

```bash
python3 -m pytest tests/unit/test_cli.py::<test_name> -q
python3 -m pytest tests/unit/test_cli_governance.py -q
```

## Common issues

| Symptom | Cause | Fix |
|---|---|---|
| `failure-lab: command not found` | Console script not on PATH | Use `python3 -m model_failure_lab <cmd>` |
| `UnknownModelAdapterError` | Model string not recognized / SDK extra missing | Install `[anthropic]`/`[openai]`, or use `demo` |
| Stray `runs/`, `reports/`, `.failure_lab/` in checkout | CLI writes to CWD | Run from a scratch dir, or `make clean` |
| `npm` not found when launching React UI | Node not installed | Install Node.js/npm (`scripts/run_react_ui.py` errors clearly if npm is absent) |

## CI reference

`.github/workflows/production.yml` (on push + PR):

- **production** (Python 3.11 and 3.12): `pip install -e .[dev]` → `ruff check` → `pytest -q` → import smoke.
- **consumer install**: build and install the wheel, check it ships no heavy ML import, run the README
  quickstart and `examples/regression_demo/run.sh` offline.
- **regression gate action**: dogfoods `action.yml` against the demo regression.
- **frontend**: typecheck, vitest, build.
