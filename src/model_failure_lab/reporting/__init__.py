"""Saved-evaluation reporting helpers with a lazy package surface."""

from __future__ import annotations

from importlib import import_module

_EXPORTS: dict[str, str] = {
    "BuiltReport": ".core",
    "CaseSummary": ".core",
    "NO_FAILURE_TYPE": ".core",
    "SavedRunArtifacts": ".load",
    "build_comparison_report": ".compare",
    "build_comparison_report_id": ".compare",
    "build_report_details_payload": ".artifacts",
    "build_report_payload": ".artifacts",
    "build_run_report": ".core",
    "build_run_report_id": ".core",
    "write_comparison_report_artifacts": ".artifacts",
    "write_report_artifacts": ".artifacts",
    "load_saved_run_artifacts": ".load",
    "summarize_case_executions": ".core",
}

__all__ = list(_EXPORTS)


def __getattr__(name: str) -> object:
    """Resolve exported reporting symbols lazily."""

    module_name = _EXPORTS.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

    module = import_module(module_name, __name__)
    value = getattr(module, name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    """Expose lazy exports to interactive help and autocomplete."""

    return sorted(set(globals()) | set(__all__))
