# UI Guide

## ui package
Purpose: maintain legacy desktop compatibility placeholders only.

Primary UI is now the web app (`webapp/frontend/` + `webapp/server/`).
Legacy desktop implementation was moved under `archive/exe_legacy/ui/`.

### Main entry points
- Active placeholders:
  - `ui/main/roundnet_matchmaking_ui.py`
  - `ui/main/player_selection_ui.py`
  - `ui/main/build_exe.py`
  - `ui/tabs/`
- Live legacy sources:
  - `archive/exe_legacy/ui/main/*`
  - `archive/exe_legacy/ui/tabs/*`
  - `archive/exe_legacy/ui/functions/*`
- Shared live module still used by webapp:
  - `ui/functions/preferences_manager.py`

### Dependencies
- Webapp imports preference defaults from `ui/functions/preferences_manager.py`.
- Legacy desktop runtime dependencies are preserved in `archive/exe_legacy/ui/*` only.

### Safe edit rules
- Do not add new product features in `ui/main`, `ui/tabs`, or archived desktop helper placeholders.
- Keep `ui/functions/preferences_manager.py` compatible for webapp defaults and preference JSON schema.
- For legacy-only fixes, edit code under `archive/exe_legacy/ui/*` and keep changes isolated.

### Typical change recipes
- “Add web UI feature”:
  1. Implement in `webapp/frontend/` + `webapp/server/`.
  2. Update `docs/WEBAPP.md`.
- “Add auto-saved preference”:
  1. Add key/default.
  2. Collect/apply value.
  3. Wire `trace_add("write", self._on_auto_save_change)`.
