# Legacy UI Structure (Archived)

This document describes the archived desktop UI module layout and how the Tkinter application
was composed. New UI work belongs in `webapp/`; these paths are retained only for critical
legacy maintenance.

## Overview

The UI has been split into a coordinator + tab modules architecture:
### main
- `archive/exe_legacy/ui/main/roundnet_matchmaking_ui.py`: main orchestrator and startup entrypoint.
- `archive/exe_legacy/ui/main/player_selection_ui.py`: backward-compatible wrapper entrypoint.
- `archive/exe_legacy/ui/main/build_exe.py`: PyInstaller build script.
### tabs
- `archive/exe_legacy/ui/tabs/session_generation_tab.py`: Session Generation tab controller. Includes the **Load Existing Session** button (📂) which opens a file dialog, deserializes a saved `.pkl`, and opens the same editor/plots tabs that appear after generating a session.
- `archive/exe_legacy/ui/tabs/games_editor_tab.py`: Games Editor tab controller.
- `archive/exe_legacy/ui/tabs/session_games_tab.py`: Session Games tab controller.
- `archive/exe_legacy/ui/tabs/plots_tabs/plots_tabs_orchestrator.py`: Plots tab controller.
- `archive/exe_legacy/ui/tabs/plots_tabs/plots_happiness_tab.py`: Happiness plots tab renderer.
- `archive/exe_legacy/ui/tabs/plots_tabs/plots_spectrum_tab.py`: Spectrum plots tab renderer.
- `archive/exe_legacy/ui/tabs/plots_tabs/plots_team_tab.py`: Team analysis plots tab renderer.
- `archive/exe_legacy/ui/tabs/plots_tabs/plots_generic_tab.py`: fallback renderer for uncategorized plots.
- `archive/exe_legacy/ui/tabs/plots_tabs/plots_base_tab.py`: shared image/zoom/scroll rendering logic for plot tabs.
### functions
- `archive/exe_legacy/ui/functions/setup_wizard.py`: first-run setup wizard and XLSX configuration flow.
- `archive/exe_legacy/ui/functions/ui_helpers.py`: shared runtime helper utilities used across archived UI modules.
- `archive/exe_legacy/ui/functions/tab_functions.py`: shared standalone tab helpers plus startup runtime helpers.
### legacy
- `archive/exe_legacy/ui/main/player_selection_ui.py`: historical wrapper that forwarded to the orchestrator.

## Startup Flow

1. `main()` in `archive/exe_legacy/ui/main/roundnet_matchmaking_ui.py` ran.
2. `_ensure_windows_tcl_env()` was called (from `archive/exe_legacy/ui/functions/tab_functions.py`) before creating Tk root.
3. First-run wizard ran (from `archive/exe_legacy/ui/functions/setup_wizard.py`) when `xlsx/xlsx_config.json` was missing.
4. Splash window is shown while core modules are loaded lazily.
5. `core/main.py` was loaded via `load_module` (from `archive/exe_legacy/ui/functions/ui_helpers.py`) and injected into tab modules.
6. `PlayerSelectionUI` is instantiated (composed from tab mixins).
7. Main window is shown and event loop starts.

## Coordinator

`PlayerSelectionUI` in `archive/exe_legacy/ui/main/roundnet_matchmaking_ui.py` is composed from mixins:

- `SessionGenerationTabMixin`
- `GamesEditorTabMixin`
- `SessionGamesTabMixin`
- `ContactTabMixin`
- `PlotsTabMixin`

This keeps tab logic isolated while preserving a single shared state object (`self`) across tabs.

Rule of thumb for approved legacy work: place cross-cutting runtime infrastructure helpers in
`archive/exe_legacy/ui/functions/ui_helpers.py`, and UI workflow/domain helpers in
`archive/exe_legacy/ui/functions/tab_functions.py`.

## Tab Layout (visual ordering)

### Session Generation tab (`archive/exe_legacy/ui/tabs/session_generation_tab.py`)

UI build order follows top-to-bottom and left-to-right:

1. Header area:
   - Logo
   - Main title
   - Selected players count
2. Action button row (left to right):
   - Preferred Pairs
   - Select All
   - Clear Selection
   - Run Session
3. Main content top pane (left to right):
   - Available Players (scrollable grid)
   - Selected Players Info
   - Console Output
4. Round Preferences bottom pane:
   - Left panel: rounds list, round count controls, games-per-round controls
   - Right panel: parameter sliders and toggles

This module also contains shared responsive/font/tooltip behavior used by all tabs.

### Games Editor tab (`archive/exe_legacy/ui/tabs/games_editor_tab.py`)

Top-to-bottom:

1. Title
2. Instructions and pending changes display
3. Scrollable rounds/games content
4. Score history strip
5. Action buttons (Undo, Apply)


Inside each round column:

- Team A panel
- VS center
- Team B panel
- Not Playing panel (when present)

### Session Games tab (`archive/exe_legacy/ui/tabs/session_games_tab.py`)

Two display modes:

- Fallback mode: one combined image with zoom/scroll.
- Interactive mode: stacked round images on the left, control panel on the right.

Interactive mode right panel order:

1. Round Order label
2. Usage instructions
3. Status label
4. Apply Changes
5. Reset Order

### Plots tab (`archive/exe_legacy/ui/tabs/plots_tabs/plots_tabs_orchestrator.py`)

The plots area is split across several modules:

- `archive/exe_legacy/ui/tabs/plots_tabs/plots_tabs_orchestrator.py`: dispatch/orchestrator that routes each PNG by category.
- `archive/exe_legacy/ui/tabs/plots_tabs/plots_happiness_tab.py`: happiness plot tabs.
- `archive/exe_legacy/ui/tabs/plots_tabs/plots_spectrum_tab.py`: spectrum plot tabs.
- `archive/exe_legacy/ui/tabs/plots_tabs/plots_team_tab.py`: team analysis plot tabs.
- `archive/exe_legacy/ui/tabs/plots_tabs/plots_generic_tab.py`: fallback tabs for other plot files.
- `archive/exe_legacy/ui/tabs/plots_tabs/plots_base_tab.py`: shared image tab rendering logic.

One tab per PNG file generated in the plots directory.

Each plot tab contains:

1. Plot title (top)
2. Scrollable/zoomable image canvas (center)
3. Horizontal and vertical scrollbars

## Setup Wizard (`archive/exe_legacy/ui/functions/setup_wizard.py`)

This file contains the dedicated first-run setup flow:

- XLSX setup paths and setup constants.
- First-run wizard and missing-value completion dialogs.
- XLSX writeback helper.

## Shared Functions (`archive/exe_legacy/ui/functions/tab_functions.py`)

This file centralizes standalone functions and shared constants:

- Splash window helper.
- Windows Tcl/Tk environment helper.
- Session Generation helper: round type priority ordering.
- Games Editor helper: happiness delta to color mapping.
- Session Games helper: out-of-place round counting.
- Plots helper: plot PNG file discovery.

## Shared Runtime Helpers (`archive/exe_legacy/ui/functions/ui_helpers.py`)

This file centralizes reusable runtime/UI infrastructure helpers used by the orchestrator and tabs, including:

- Module loading helper (`load_module`) for lazy core imports.
- App/window icon helper (`set_window_icon_from_logo`).
- Console output redirection helper (`ConsoleRedirector`).
- Progress UI helper (`ProgressDialog`).

## Compatibility and Entry Points

- Historical entrypoint: `archive.exe_legacy.ui.main.roundnet_matchmaking_ui:main`
- Current compatibility command: `roundnet-matchmaking` (reports that the desktop UI is archived)
- `ui.main.player_selection_ui` is an archived-path placeholder, not an active wrapper.

## Build Integration

The historical `archive/exe_legacy/ui/main/build_exe.py` used:

- `ENTRYPOINT = "ui/main/roundnet_matchmaking_ui.py"`

and copies the split UI modules into the build output so runtime imports resolve correctly.