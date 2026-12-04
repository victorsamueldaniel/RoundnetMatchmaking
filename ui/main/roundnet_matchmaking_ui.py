"""Archived desktop UI launcher placeholder.

Desktop app is archived. Use the web app instead.
Legacy implementation: archive/exe_legacy/ui/main/roundnet_matchmaking_ui.py
"""


def main():
    raise RuntimeError(
        "Desktop EXE/UI is archived. "
        "Use the web app runtime under webapp/. "
        "Legacy desktop source is in archive/exe_legacy/ui/main/"
    )


class PlayerSelectionUI:  # compatibility symbol
    def __init__(self, *args, **kwargs):
        raise RuntimeError(
            "PlayerSelectionUI is archived with the desktop app. "
            "Use the web app interface under webapp/."
        )


if __name__ == "__main__":
    main()
