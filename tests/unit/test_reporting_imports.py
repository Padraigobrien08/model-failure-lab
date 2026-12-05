from __future__ import annotations

import importlib
import sys

import pytest


def _purge_modules(*prefixes: str) -> None:
    for name in list(sys.modules):
        if any(name == prefix or name.startswith(f"{prefix}.") for prefix in prefixes):
            sys.modules.pop(name, None)


def test_reporting_package_import_stays_light() -> None:
    had_matplotlib = "matplotlib" in sys.modules
    _purge_modules("model_failure_lab.reporting")

    reporting = importlib.import_module("model_failure_lab.reporting")

    if not had_matplotlib:
        assert "matplotlib" not in sys.modules
    assert "build_run_report" in reporting.__all__
    assert "build_comparison_report" in reporting.__all__


def test_reporting_package_keeps_representative_exports_reachable() -> None:
    _purge_modules("model_failure_lab.reporting")

    reporting = importlib.import_module("model_failure_lab.reporting")
    core = importlib.import_module("model_failure_lab.reporting.core")
    compare = importlib.import_module("model_failure_lab.reporting.compare")

    assert reporting.build_run_report is core.build_run_report
    assert reporting.build_comparison_report is compare.build_comparison_report


def test_every_export_resolves() -> None:
    # The lazy map is strings; a stale entry would only fail when someone reached for it.
    _purge_modules("model_failure_lab.reporting")
    reporting = importlib.import_module("model_failure_lab.reporting")
    for name in reporting.__all__:
        getattr(reporting, name)


def test_removed_legacy_exports_are_plain_attribute_errors() -> None:
    # The legacy benchmark reporting surface was removed (archived at the
    # `archive/legacy-ml-stack` tag); its names are now simply not attributes.
    _purge_modules("model_failure_lab.reporting")
    reporting = importlib.import_module("model_failure_lab.reporting")
    with pytest.raises(AttributeError, match="has no attribute 'build_report_metadata'"):
        reporting.build_report_metadata
