"""Centralized default parameters and merge helpers.

This module loads core/default_parameters.json once and exposes canonical defaults
for server/core runtime use.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any


_DEFAULTS_PATH = Path(__file__).with_name("default_parameters.json")
_EXTRA_SESSION_PATHS = {
    "num_iter": ("num_iter",),
    "weight_same_teammate": ("weight_same_teammate",),
    "never_met_bonus_per_player": ("never_met_bonus_per_player",),
    "never_met_bonus_cap": ("never_met_bonus_cap",),
    "lambda_weight": ("happiness", "lambda_weight"),
    "percentile": ("happiness", "percentile"),
}


def _load_defaults_file() -> dict:
    with _DEFAULTS_PATH.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("core/default_parameters.json must contain a JSON object.")
    return data


def _deep_copy(value: Any) -> Any:
    return copy.deepcopy(value)


def _merge_known(defaults: dict, overrides: dict | None, path: str = "") -> tuple[dict, list[str]]:
    """Merge only known keys from overrides into defaults.

    Unknown keys are ignored and returned in the unknown-path list.
    """
    merged = _deep_copy(defaults)
    unknown: list[str] = []
    if not isinstance(overrides, dict):
        return merged, unknown

    for key, value in overrides.items():
        key_path = f"{path}.{key}" if path else key
        if key not in defaults:
            unknown.append(key_path)
            continue
        default_value = defaults[key]
        if isinstance(default_value, dict) and isinstance(value, dict):
            child, child_unknown = _merge_known(default_value, value, key_path)
            merged[key] = child
            unknown.extend(child_unknown)
        else:
            merged[key] = _deep_copy(value)
    return merged, unknown


def _warn_unknown(unknown_paths: list[str], prefix: str = "") -> None:
    if not unknown_paths:
        return
    head = f"{prefix}: " if prefix else ""
    print(
        f"Warning: ignored unknown parameter key(s): {head}{', '.join(sorted(set(unknown_paths)))}"
    )


PARAMETER_DEFAULTS = _load_defaults_file()
UI_DEFAULTS = _deep_copy(PARAMETER_DEFAULTS.get("ui", {}))
EXTRA_DEFAULTS = _deep_copy(PARAMETER_DEFAULTS.get("extra_parameters", {}))
SESSION_PARAM_DEFAULTS = _deep_copy(PARAMETER_DEFAULTS.get("session_params", {}))
SESSION_PARAM_DEFAULTS["extra_parameters"] = _deep_copy(EXTRA_DEFAULTS)
for _key, _path in _EXTRA_SESSION_PATHS.items():
    _cur = EXTRA_DEFAULTS
    _found = True
    for _segment in _path:
        if not isinstance(_cur, dict) or _segment not in _cur:
            _found = False
            break
        _cur = _cur[_segment]
    if _found:
        SESSION_PARAM_DEFAULTS[_key] = _deep_copy(_cur)


def get_defaults_snapshot() -> dict[str, dict]:
    defaults = _load_defaults_file()
    extra_defaults = _deep_copy(defaults.get("extra_parameters", {}))
    session_defaults = _deep_copy(defaults.get("session_params", {}))
    session_defaults["extra_parameters"] = _deep_copy(extra_defaults)
    for key, path in _EXTRA_SESSION_PATHS.items():
        cur = extra_defaults
        found = True
        for segment in path:
            if not isinstance(cur, dict) or segment not in cur:
                found = False
                break
            cur = cur[segment]
        if found:
            session_defaults[key] = _deep_copy(cur)
    return {
        "parameters": defaults,
        "ui": _deep_copy(defaults.get("ui", {})),
        "extra_parameters": extra_defaults,
        "session_params": session_defaults,
    }


def get_default(path: str) -> Any:
    """Return a canonical default by dot-path from core/default_parameters.json.

    Raises KeyError when a path segment is missing so callers do not silently
    fall back to duplicated literals.
    """
    cur = get_defaults_snapshot()["parameters"]
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur:
            raise KeyError(f"Unknown default parameter path: {path}")
        cur = cur[key]
    return _deep_copy(cur)


def get_parameter(params: dict | None, path: str) -> Any:
    """Return a value from a resolved params dict or canonical defaults.

    - If `params` contains the dot-path, return that value.
    - Otherwise, return canonical default from default_parameters.json.
    """
    cur = params if isinstance(params, dict) else {}
    found = True
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur:
            found = False
            break
        cur = cur[key]
    if found:
        return _deep_copy(cur)
    return get_default(path)


def resolve_extra_parameters(
    overrides: dict | None,
    *,
    warn_unknown: bool = False,
    warn_prefix: str = "extra_parameters",
) -> tuple[dict, list[str]]:
    merged, unknown = _merge_known(
        get_defaults_snapshot()["extra_parameters"], overrides, ""
    )
    if warn_unknown:
        _warn_unknown(unknown, warn_prefix)
    return merged, unknown


def resolve_session_params(
    overrides: dict | None,
    *,
    warn_unknown: bool = False,
    warn_prefix: str = "params",
) -> tuple[dict, list[str]]:
    snapshot = get_defaults_snapshot()
    base = _deep_copy(snapshot["session_params"])
    override_obj = overrides if isinstance(overrides, dict) else {}
    extra_override = override_obj.get("extra_parameters")
    if not isinstance(extra_override, dict):
        extra_override = {}
    else:
        extra_override = _deep_copy(extra_override)

    for key, path in _EXTRA_SESSION_PATHS.items():
        if key not in override_obj:
            continue
        cur = extra_override
        for segment in path[:-1]:
            child = cur.get(segment)
            if not isinstance(child, dict):
                child = {}
                cur[segment] = child
            cur = child
        cur[path[-1]] = _deep_copy(override_obj[key])

    session_override_obj = {
        key: value
        for key, value in override_obj.items()
        if key not in _EXTRA_SESSION_PATHS
    }

    extra_merged, extra_unknown = resolve_extra_parameters(
        extra_override,
        warn_unknown=warn_unknown,
        warn_prefix=f"{warn_prefix}.extra_parameters",
    )

    merged, unknown = _merge_known(base, session_override_obj, "")
    merged["extra_parameters"] = extra_merged
    for key, path in _EXTRA_SESSION_PATHS.items():
        cur = extra_merged
        found = True
        for segment in path:
            if not isinstance(cur, dict) or segment not in cur:
                found = False
                break
            cur = cur[segment]
        if found:
            merged[key] = _deep_copy(cur)

    if warn_unknown:
        _warn_unknown(unknown, warn_prefix)
    return merged, unknown + extra_unknown
