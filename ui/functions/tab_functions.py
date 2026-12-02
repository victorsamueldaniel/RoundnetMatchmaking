"""Archived desktop tab helper placeholder.

Desktop tab helpers were moved to archive/exe_legacy/ui/functions/tab_functions.py.
"""


def __getattr__(name):
    raise RuntimeError(
        "Desktop tab helpers are archived. "
        "Use the web app UI layer. "
        "Legacy code is in archive/exe_legacy/ui/functions/tab_functions.py"
    )
