# Desktop EXE Legacy Archive

## Status
The desktop exe application path is archived.

## Scope
Archived/legacy desktop areas include, notably:
- `ui/main/build_exe.py`
- `ui/main/player_selection_ui.py`
- `ui/main/roundnet_matchmaking_ui.py`
- Desktop tab/mixin flows under `ui/tabs/` when they are exe-only in practice
- Desktop-only helper modules in `ui/functions/`:
	- `ui/functions/ui_helpers.py`
	- `ui/functions/setup_wizard.py`
	- `ui/functions/tab_functions.py`
	- `ui/functions/bug_reporter.py`

## Archived directory copies
Snapshot copies are stored under:
- `archive/exe_legacy/ui/main/build_exe.py`
- `archive/exe_legacy/ui/main/player_selection_ui.py`
- `archive/exe_legacy/ui/main/roundnet_matchmaking_ui.py`
- `archive/exe_legacy/ui/tabs/` (full legacy desktop tabs)
- `archive/exe_legacy/ui/functions/` (desktop-only helper modules)

## Active-path placeholders
The active `ui/main/`, `ui/tabs/`, and archived modules in `ui/functions/` now contain
placeholder modules only, designed to fail fast with a clear "desktop archived" message.
This prevents new feature work from being added to legacy desktop paths.

## Policy
- Do not implement new product features in the exe pathway.
- Mainline feature work must target the web app (`webapp/frontend/`, `webapp/server/`).
- Desktop changes are allowed only for critical legacy maintenance explicitly requested by maintainers.

## If a legacy fix is required
1. Keep the patch minimal and isolated.
2. Do not refactor archived components broadly.
3. Add a short note in changelog entries that the change is legacy maintenance only.
4. Confirm no unintended impact on webapp behavior.
