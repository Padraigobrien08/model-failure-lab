# Architecture

> Baseline audit, generated 2026-06-29. Supersedes the previous short architecture note. Describes
> the repository **as-is**. This document focuses on cross-file structure that requires reading
> multiple files to understand.

## Core product loop

```
run -> report -> compare -> harvest -> promote -> rerun
```

1. `failure-lab run` executes a dataset with a model adapter + classifier, then writes run artifacts.
2. `failure-lab report` summarizes one run into report artifacts.
3. `failure-lab compare` computes baseline vs candidate deltas and signal drivers.
4. `failure-lab harvest` selects failure/regression cases into a draft pack.
5. `failure-lab dataset promote` creates an immutable curated dataset version.
6. A rerun against promoted datasets closes the reliability loop.

## Directory structure

```text
model-failure-lab/
├── src/model_failure_lab/      # Python package (66 .py files, ~23k LOC)
│   ├── cli.py                  # Single argparse surface (4,980 LOC, 46 handlers)
│   ├── __main__.py             # `python -m model_failure_lab` entry
│   ├── adapters/               # Model adapters (demo/ollama/anthropic/openai)
│   ├── classifiers/            # Failure classifiers + registry
│   ├── runner/                 # Run execution + artifact writing
│   ├── storage/                # CWD-relative artifact layout (layout.py)
│   ├── schemas/                # Core dataclasses (Run/Result/Report/PromptCase)
│   ├── datasets/               # Dataset load/bundled/local/evolution
│   ├── reporting/              # Run reports, comparison deltas, signals, HTML export
│   ├── index/                  # Derived SQLite query index
│   ├── analysis/               # Grounded insight reports over the index
│   ├── governance/             # Policy/gates/lifecycle/portfolio
│   ├── harvest/                # Harvest + promotion seams
│   ├── clusters.py             # Recurring failure clusters
│   ├── history.py              # Run/comparison/dataset history
│   └── testing/                # Insight fixture workspace builders (test support)
├── scripts/                    # query_bridge (UI), run_react_ui, release_facts, fixtures, smoke
├── frontend/                   # React 19 + Vite operator console
├── tests/unit/                 # 59 test files
├── docs/                       # This documentation set
├── Makefile, pyproject.toml    # Build/dev entry points
└── .github/workflows/production.yml  # CI
```

> The repository used to also hold a CivilComments/DistilBERT robustness benchmark (models,
> mitigations, perturbations, a Streamlit UI). It was removed after 0.17.0 and is archived at the
> `archive/legacy-ml-stack` tag.

## Major modules and responsibilities

| Module | Responsibility | Key files |
|---|---|---|
| `cli.py` | Argparse command surface; one `_handle_*` per command; orchestration | `cli.py` |
| `adapters/` | `ModelAdapter` protocol + registry; demo/ollama/anthropic/openai backends | `contracts.py`, `registry.py`, `*_adapter.py` |
| `classifiers/` | Classifier protocol + registry + built-in heuristics | `contracts.py`, `registry.py` |
| `runner/` | Execute a dataset case-by-case; build run/results artifacts | `execute.py`, `artifacts.py`, `contracts.py`, `identity.py` |
| `storage/` | Deterministic CWD-relative artifact paths and JSON IO | `layout.py`, `json_artifacts.py` |
| `schemas/` | Canonical dataclasses + payload validation + failure taxonomy | `contracts.py`, `taxonomy.py` |
| `datasets/` | Load bundled/local datasets; dataset evolution & versioning | `bundled.py`, `local.py`, `load.py`, `evolution.py` |
| `reporting/` | Build run reports & comparison deltas/signals; HTML export | `core.py`, `compare.py`, `signals.py`, `load.py`, `artifacts.py`, `html.py` |
| `index/` | Build/query the derived SQLite index; contract validation | `builder.py` (1,116 LOC), `query.py`, `contracts.py` |
| `analysis/` | Grounded insight reports + comparison explainers + prompt builder | `summarizer.py`, `comparison_explainer.py`, `prompt_builder.py`, `contracts.py` |
| `governance/` | Recommendations, gates, lifecycle, portfolio planning/execution/outcomes | `policy.py`, `gates.py`, `workflow.py`, `portfolio.py` (1,340 LOC), `execution.py` (1,029 LOC), `outcomes.py`, `baselines.py`, `intelligence.py`, `lifecycle.py` |
| `harvest/` | Harvest failing/regressing cases; review duplicates; promote | `pipeline.py`, `review.py` |
| `clusters.py` / `history.py` | Recurring cluster summaries; deterministic history snapshots | — |

## How components communicate

- **In-process function calls only.** There is no network service, message bus, or RPC layer. The CLI
  imports library functions directly.
- **Filesystem as the integration contract.** Commands hand off through JSON artifacts on disk
  (`runs/`, `reports/`, `datasets/`, `governance/`) and a derived SQLite index (`.failure_lab/`).
- **Cross-process handoff to the React UI** is one-directional and read-only via the
  `FAILURE_LAB_ARTIFACT_ROOT` environment variable; the UI parses static artifacts.
- **Registries** decouple the runner from concrete backends: `adapters/registry.py` resolves a
  `--model` string to a `ModelAdapter`; `classifiers/registry.py` resolves a classifier.

## Control flow (production `run`)

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as cli.py (_handle_run)
    participant DS as datasets.load
    participant REG as adapters/classifiers registry
    participant EX as runner.execute
    participant ST as storage.layout / json_artifacts
    U->>CLI: failure-lab run --dataset D --model M
    CLI->>DS: load dataset D (bundled or local JSON)
    CLI->>REG: resolve adapter(M) + classifier
    CLI->>EX: execute(dataset, adapter, classifier)
    loop each prompt case
        EX->>REG: adapter.generate(request)
        EX->>REG: classifier.classify(output, expectations)
    end
    EX-->>CLI: DatasetRunExecution (run + results)
    CLI->>ST: write runs/<run_id>/run.json + results.json
    CLI-->>U: run summary (id, counts, failure rate)
```

`report`, `compare`, `harvest`, and `index rebuild` follow the same shape: load artifacts from disk,
compute deterministic dataclasses, write artifacts back, print a summary.

## Important design patterns

| Pattern | Where | Notes |
|---|---|---|
| Registry / pluggable backends | `adapters/registry.py`, `classifiers/registry.py` | `--model`/classifier strings resolved to implementations; raises `UnknownModelAdapterError` / `UnknownClassifierError` |
| Protocol-based interfaces | `adapters/contracts.py` (`ModelAdapter(Protocol)`), `classifiers/contracts.py` | Structural typing for adapters/classifiers |
| Immutable value objects | 31 modules use `@dataclass` | Run/Result/Report and most summaries are dataclasses |
| Deterministic serialization | `storage/json_artifacts.py`, segment normalizers in `storage/layout.py` | Sorted keys + slugified IDs ⇒ reproducible artifacts |
| Derived read model (CQRS-ish) | `index/builder.py` → SQLite; `query.py` reads | Index is a rebuildable projection over canonical JSON |
| Handler dispatch | `cli.py` `set_defaults(handler=...)` | Each subparser binds a `_handle_*` function |

## External integrations

| Integration | Mechanism | Required when |
|---|---|---|
| Anthropic API | `adapters/anthropic_adapter.py` (imports `anthropic`) | `--model anthropic:*`; needs `[anthropic]` extra + API key |
| OpenAI API | `adapters/openai_adapter.py` (imports `openai`) | OpenAI model names; needs `[openai]` extra + API key |
| Ollama (local) | `adapters/ollama_adapter.py` | `--model ollama:*`; needs local Ollama runtime |
| Operator console | saved artifacts via `FAILURE_LAB_ARTIFACT_ROOT`, read by `frontend/server/artifactBridge.ts` (which shells into `scripts/query_bridge.py`) | UI usage |

> API keys: read from environment by the respective SDKs. The repo does not vendor a secrets loader;
> `.env*` is gitignored.

## Configuration management

Configuration is primarily CLI flags. The artifact root is the current working directory unless
`--root` is passed (`storage/layout.py:project_root`). Governance policy defaults live in code and
can be overridden by CLI flags / policy files (`governance/policy.py`).

Environment variables (see `docs/setup.md` for the full table):

| Variable | Consumer | Effect |
|---|---|---|
| `FAILURE_LAB_ARTIFACT_ROOT` | React UI / `scripts/run_react_ui.py` | Workspace the UI reads |

## Artifact model

Production artifacts (under the active root / `--root`):

| Artifact | Path | Writer |
|---|---|---|
| Dataset | `datasets/<id>.json` | `storage/layout.dataset_file` |
| Run | `runs/<run_id>/run.json`, `results.json` | `runner/artifacts.py` |
| Report | `reports/<report_id>/report.json`, `report_details.json` | `reporting/` |
| Governance | `governance/lifecycle_actions/`, `governance/portfolio_plans/`, … | `storage/layout.py` |
| Query index | `.failure_lab/query_index.sqlite3` | `index/builder.py` |

See `docs/artifact-model.md` for payload examples.
