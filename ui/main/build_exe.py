"""Archived desktop build script placeholder.

Desktop EXE packaging was moved to archive/exe_legacy/ui/main/build_exe.py.
"""


def build_exe(*args, **kwargs):
    raise RuntimeError(
        "Desktop build script is archived. "
        "Mainline product target is webapp/. "
        "Legacy builder is in archive/exe_legacy/ui/main/build_exe.py"
    )


if __name__ == "__main__":
    raise SystemExit(
        "Desktop EXE build is archived. Use webapp deployment workflow instead."
    )
