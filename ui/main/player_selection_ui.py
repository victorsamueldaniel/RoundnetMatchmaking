"""Archived legacy wrapper.

Desktop app wrapper is archived. Use the web app instead.
Legacy implementation: archive/exe_legacy/ui/main/player_selection_ui.py
"""

from ui.main.roundnet_matchmaking_ui import PlayerSelectionUI, main

__all__ = ["PlayerSelectionUI", "main"]


if __name__ == "__main__":
    main()
