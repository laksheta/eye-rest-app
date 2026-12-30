"""Windows 'Start with Windows' integration via HKCU Run registry key."""

from __future__ import annotations

import sys
from pathlib import Path

RUN_KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_VALUE_NAME = "EyeRestApp"


def default_launcher_path() -> Path:
    """Locate the repository/project silent launcher script (launch.pyw)."""
    # src/eye_rest/autostart.py -> project root is two levels above src/
    return Path(__file__).resolve().parents[2] / "launch.pyw"


def build_launch_command(launcher_path: Path | None = None) -> str:
    """Build a silent launch command string for the Windows Run registry key.

    Supports both frozen PyInstaller executables (EyeRestApp.exe) and
    source/venv launches via pythonw.exe + launch.pyw.
    """
    if getattr(sys, "frozen", False) and launcher_path is None:
        return f'"{Path(sys.executable)}"'
    python_exe = Path(sys.executable)
    pythonw_exe = python_exe.with_name("pythonw.exe")
    runner = pythonw_exe if pythonw_exe.exists() else python_exe
    target = launcher_path or default_launcher_path()
    return f'"{runner}" "{target}"'


def is_start_with_windows_enabled() -> bool:
    """Return True if the EyeRestApp startup entry exists in HKCU Run."""
    if sys.platform != "win32":
        return False
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_READ) as key:
            value, _ = winreg.QueryValueEx(key, RUN_VALUE_NAME)
            return bool(value)
    except FileNotFoundError:
        return False
    except OSError:
        return False


def set_start_with_windows(enabled: bool, command: str | None = None) -> None:
    """Enable or disable automatic launch at Windows sign-in."""
    if sys.platform != "win32":
        return
    import winreg

    with winreg.OpenKey(
        winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE
    ) as key:
        if enabled:
            cmd = command or build_launch_command()
            winreg.SetValueEx(key, RUN_VALUE_NAME, 0, winreg.REG_SZ, cmd)
        else:
            try:
                winreg.DeleteValue(key, RUN_VALUE_NAME)
            except FileNotFoundError:
                pass
