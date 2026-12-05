# scripts/

| Script | Role |
|---|---|
| `query_bridge.py` | The operator console's engine bridge. `frontend/server/artifactBridge.ts` shells into it for every read endpoint that needs the engine, and for the three dataset write endpoints. Its payloads are a committed contract — see `tests/fixtures/bridge/` and `tests/unit/test_bridge_payload_contract.py`. |
| `generate_insight_fixture.py` | Regenerates the deterministic fixture workspace the tests and the bridge contract build against (`docs/fixture-workspace.md`). |
| `smoke_package_install.py` | Clean-install smoke check used when validating a build. |
| `run_react_ui.py` | Thin launcher for `npm --prefix frontend run dev`. The documented way to start the console is that npm command directly (`frontend/README.md`). |
| `_bootstrap.py` | Puts `src/` on `sys.path` so a script can run from a checkout without installing. |

The scripts that drove the old CivilComments/DistilBERT benchmark were removed; they are
archived at the `archive/legacy-ml-stack` tag. New production features do not go here; see
`docs/code-map.md`.
