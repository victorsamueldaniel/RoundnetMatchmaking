"""Archived desktop bug reporter placeholder.

Desktop bug reporter was moved to archive/exe_legacy/ui/functions/bug_reporter.py.
"""


def __getattr__(name):
    raise RuntimeError(
        "Desktop bug reporter is archived. "
        "Use webapp/server logging and error handling. "
        "Legacy code is in archive/exe_legacy/ui/functions/bug_reporter.py"
    )
