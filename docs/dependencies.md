# Dependency Analysis

> Baseline audit, generated 2026-06-29. Declared dependencies from `pyproject.toml` and
> `frontend/package.json`. Installed versions observed via `pip list` in the audit environment.

## Python — declared (`pyproject.toml`)

### Runtime (hard)

| Package | Why it exists |
|---|---|
| `PyYAML` | Reads and writes the governance files `governance/policy.yml` and `governance/waivers.yml` (`governance/gates.py`). The **only** mandatory runtime dependency. |

> Everything else in the core loop (run/report/compare/harvest/index over JSON) is the standard
> library (`argparse`, `json`, `sqlite3`, `pathlib`, `dataclasses`).

### Optional extras

| Extra | Packages | Why it exists |
|---|---|---|
| `anthropic` | `anthropic` | `AnthropicAdapter` for `--model anthropic:*` |
| `openai` | `openai>=1.0.0` | `OpenAIAdapter` for OpenAI model names |
| `dev` | `pytest`, `ruff` | Test + lint |

### Build / publish (via `Makefile`, not in `pyproject` deps)

| Tool | Use |
|---|---|
| `setuptools>=68`, `wheel` | Build backend (`[build-system]`) |
| `build` | `make build` |
| `twine` | `make verify-dist`, `make publish` |

## Frontend — declared (`frontend/package.json`)

### Runtime

| Package | Why |
|---|---|
| `react` ^19.1.0, `react-dom` ^19.1.0 | UI framework |
| `react-router-dom` ^6.30.0 | Client-side routing (route files in `frontend/src/app/routes/`) |
| `class-variance-authority` ^0.7.1, `clsx` ^2.1.1, `tailwind-merge` ^3.3.0 | Tailwind class composition utilities |
| `lucide-react` ^0.511.0 | Icons |

### Dev

| Package | Why |
|---|---|
| `vite` ^5.4.19, `@vitejs/plugin-react` ^4.4.1 | Build/dev server |
| `typescript` ^5.8.3, `@types/*` | Typing |
| `vitest` ^3.1.3, `@testing-library/*`, `jsdom` | Tests (28 test files under `frontend/src/**/__tests__`) |
| `tailwindcss` ^3.4.17, `postcss` ^8.5.3, `autoprefixer` ^10.4.21 | Styling pipeline |

## Dependency graph (high level)

```mermaid
flowchart TD
    subgraph Prod[Production CLI]
        STDLIB[Python stdlib: argparse/json/sqlite3/dataclasses]
        YAML[PyYAML]
    end
    subgraph Adapters[Adapters - optional]
        ANTH[anthropic]
        OAI[openai]
        OLL[ollama runtime]
    end
    subgraph UI[Frontend]
        REACT[react 19] --> RR[react-router 6]
        VITE[vite 5] --> VITEST[vitest]
    end
    Prod --> Adapters
    Prod -. static artifacts .-> UI
```

## Removed

The `legacy` (torch, transformers, pandas, scikit-learn, pyarrow, matplotlib, wilds) and `ui`
(streamlit) extras were removed with the CivilComments/DistilBERT benchmark they served. That code
is archived at the `archive/legacy-ml-stack` tag. This also removed the numpy/pandas ABI mismatch
that used to block the full test run.

## Observations

- The production runtime footprint is intentionally tiny (stdlib + PyYAML). This is a strength for the
  supported path.
- Two npm projects exist conceptually but only `frontend/package.json` is real; the repo root has no
  `package.json`.
