"""Backward-compatible wrapper for the archived desktop UI path.

ARCHIVED LEGACY: Keep this module for compatibility only.
Primary product UI/runtime is now the web app (`webapp/`).
"""

from ui.main.roundnet_matchmaking_ui import PlayerSelectionUI, main

__all__ = ["PlayerSelectionUI", "main"]


if __name__ == "__main__":
    main()
