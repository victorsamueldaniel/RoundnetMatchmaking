"""Archived desktop setup wizard placeholder.

Desktop setup wizard was moved to archive/exe_legacy/ui/functions/setup_wizard.py.
"""


def __getattr__(name):
    raise RuntimeError(
        "Desktop setup wizard is archived. "
        "Use the web app setup flow. "
        "Legacy code is in archive/exe_legacy/ui/functions/setup_wizard.py"
    )
