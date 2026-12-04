# Dependency Map

This document captures the main module relationships and critical call flows.

## High-level domains
- `core/`: algorithm, data model, persistence helpers, charting, and orchestration.
- `webapp/`: primary UI/runtime (frontend + FastAPI server).
- `ui/`: legacy desktop compatibility placeholders + shared preferences defaults.
- `archive/exe_legacy/ui/`: archived desktop implementation sources.
- `tests/`: script tests and pytest tests covering model, algorithm, persistence, and integration guarantees.

## Critical call flows

```text
webapp.server.app -> core.algorithm.* | data: player sets / config params | risk: medium
webapp.server.app -> core.session_codec.* | data: session document schema | risk: medium
webapp.server.app -> ui.functions.preferences_manager._UI_DEFAULTS | data: UI defaults JSON schema | risk: low
core.main -> core.algorithm.* | data: session generation inputs | risk: medium
core.main -> core.happiness_breakdown.* | data: generated rounds / scores | risk: low
archive.exe_legacy.ui.tabs.session_games_tab -> core.pickle_helper.* | data: SessionOfRounds pickle files | risk: high
core.pickle_helper.* -> core.models.SessionOfRounds | data: .pkl schema fields | risk: high
archive.exe_legacy.ui.functions.setup_wizard -> core.data_loader.* | data: xlsx/xlsx_config.json + source xlsx files | risk: medium
core.charts.* -> core.models.* | data: scores / rounds / players | risk: low
tests.run_script_tests -> tests/test_session_diagram_sync.py | data: docs/diagrams/session_creation/session_diagram_registry.json | risk: low
```

## Notes
- Pickle compatibility is sensitive to changes in classes under `core/models.py`.
- Desktop legacy code uses archived `load_module()` helper in `archive/exe_legacy/ui/functions/ui_helpers.py`.
- Preference key renames require migration handling to avoid silent fallback to defaults.
