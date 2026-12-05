"""`scripts/run_react_ui.py`: the launcher for the React operator console.

Moved out of `test_script_entrypoints.py` when the legacy ML stack was removed. That file
imported torch / pandas / scikit-learn at module level, so without the `[legacy]` extra it
never ran, and neither did these two tests for a production script.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from scripts.run_react_ui import run_command

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_run_react_ui_command_builds_vite_invocation():
    captured: dict[str, object] = {}

    def fake_runner(command: list[str], cwd: Path, env: dict[str, str]) -> int:
        captured["command"] = command
        captured["cwd"] = cwd
        captured["env_has_path"] = "PATH" in env
        return 0

    result = run_command(["--host", "0.0.0.0", "--port", "4310"], runner=fake_runner)

    assert result.status == "completed"
    assert captured["command"] == [
        "npm",
        "--prefix",
        "frontend",
        "run",
        "dev",
        "--",
        "--host",
        "0.0.0.0",
        "--port",
        "4310",
    ]
    assert Path(captured["cwd"]) == PROJECT_ROOT
    assert captured["env_has_path"] is True
    assert result.extras["host"] == "0.0.0.0"
    assert result.extras["port"] == 4310


def test_run_react_ui_nonzero_exit_is_failed():
    result = run_command([], runner=lambda command, cwd, env: 1)
    assert result.status == "failed"


def test_direct_script_help_runs_without_manual_pythonpath():
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    result = subprocess.run(
        [sys.executable, "scripts/run_react_ui.py", "--help"],
        cwd=PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
