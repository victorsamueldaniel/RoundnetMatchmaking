"""Archived desktop helper module.

This module is intentionally kept as a compatibility placeholder.
Desktop UI helpers were moved to archive/exe_legacy/ui/functions/ui_helpers.py.
"""


def __getattr__(name):
    raise RuntimeError(
        "Desktop UI helper module is archived. "
        "Use the web app runtime under webapp/. "
        "Legacy code is in archive/exe_legacy/ui/functions/ui_helpers.py"
    )
