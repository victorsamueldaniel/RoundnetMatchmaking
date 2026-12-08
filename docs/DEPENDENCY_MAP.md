# Dependency Map

This document captures the main module relationships and critical call flows.

## High-level domains
- `core/`: algorithm, data model, persistence helpers, charting, and orchestration.
- `webapp/`: primary UI/runtime (frontend + FastAPI server).
- `ui/`: legacy desktop compatibility placeholders + shared preferences defaults.
- `archive/exe_legacy/ui/`: archived desktop implementation sources.
- `tests/`: script tests and pytest tests covering model, algorithm, persistence, and integration guarantees.

## Critical call flows

## Critical call flows

| Source | Target | Data contract | Risk |
|---|---|---|---|
| `webapp.server.app` | `core.algorithm.*` | player sets / config params | medium |
| `webapp.server.app` | `core.session_codec.*` | session document schema | medium |
| `webapp.server.app` | `ui.functions.preferences_manager._UI_DEFAULTS` | UI defaults JSON schema | low |
| `core.main` | `core.algorithm.*` | session generation inputs | medium |
| `core.main` | `core.happiness_breakdown.*` | generated rounds / scores | low |
| `archive.exe_legacy.ui.tabs.session_games_tab` | `core.pickle_helper.*` | `SessionOfRounds` pickle files | high |
| `core.pickle_helper.*` | `core.models.SessionOfRounds` | `.pkl` schema fields | high |
| `archive.exe_legacy.ui.functions.setup_wizard` | `core.data_loader.*` | `xlsx` / `xlsx_config.json` + source `xlsx` files | medium |
| `core.charts.*` | `core.models.*` | scores / rounds / players | low |
| `tests.run_script_tests` | `tests/test_session_diagram_sync.py` | `docs/diagrams/session_creation/session_diagram_registry.json` | low |

## Notes
- Pickle compatibility is sensitive to changes in classes under `core/models.py`.
- Desktop legacy code uses archived `load_module()` helper in `archive/exe_legacy/ui/functions/ui_helpers.py`.
- Preference key renames require migration handling to avoid silent fallback to defaults.
