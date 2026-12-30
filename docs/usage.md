# Setup & Usage

[Project overview](../README.md)

## Requirements

- Windows 10/11 (single or multi-monitor setup)
- Python 3.12+ (tested on Python 3.14)

## First-time setup

From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Running silently (no terminal window)

Launch the background app with `pythonw.exe` (Windows' windowless Python runner):

```powershell
.\.venv\Scripts\pythonw.exe launch.pyw
```

You can also create a Windows shortcut to `.\.venv\Scripts\pythonw.exe` with argument `launch.pyw`, or enable **Start with Windows** inside the app's **Settings** dialog (writes a per-user entry under `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`).

## Controls & behavior

- **System tray icon:** Hover to view remaining time; right-click for **Pause** (`15m` / `30m` / `1h` / `Until resumed`), **Take Break Now**, **Settings**, and **Quit**; double-click to open **Settings**.
- **Pre-break warning pill:** Appears in the bottom-right corner of the primary monitor (default 10 seconds before lock) with **+5m** (snooze) and **Pause** buttons without stealing keyboard focus.
- **Multi-monitor break overlay:** Covers every connected monitor with a calm dark screen. The primary monitor shows the countdown, *"Look ~6m away · Relax your eyes"*, and a subtle **Skip (Esc)** button; secondary monitors stay clean. Press `Esc` or click **Skip** at any time to unlock immediately.
- **Settings file:** Stored automatically at `%APPDATA%\EyeRestApp\config.json`.
- **Single-instance guard:** Launching the app a second time exits quietly so you never get duplicate tray icons.

## Running automated tests

```powershell
.\.venv\Scripts\pytest
```
