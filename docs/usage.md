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

- **Two-tier break schedule:** Runs a continuous loop of short 20-20-20 microbreaks (default **20 min work → 20 sec break**) plus periodic long breaks (default **5 min every 3 cycles**, i.e., hourly). You can adjust intervals (e.g., **15 min every 6 cycles** for the AOA 2-hour rule) or disable long breaks in **Settings** (see [Research & references](research.md)).
- **System tray icon:** Hover to view remaining time (shows whether the upcoming pause is a short break or a long break); right-click for **Pause** (`15m` / `30m` / `1h` / `Until resumed`), **Take Break Now**, **Settings**, and **Quit**; double-click to open **Settings**.
- **Pre-break warning pill:** Appears in the bottom-right corner of the primary monitor (default 10 seconds before lock, displaying `"Break in 10s"` or `"Long break in 10s"`) with **+5m** (snooze) and **Pause** buttons without stealing keyboard focus.
- **Multi-monitor break overlay:** Covers every connected monitor with a calm dark screen. The primary monitor shows the countdown, a tailored cue (*"Look ~6m away · Blink & relax your eyes"* for short breaks, or *"Long break · Stand up, stretch & rest your eyes"* for long breaks), and a subtle **Skip (Esc)** button; secondary monitors stay clean. Press `Esc` or click **Skip** at any time to unlock immediately.
- **Settings file:** Stored automatically at `%APPDATA%\EyeRestApp\config.json`.
- **Single-instance guard:** Launching the app a second time exits quietly so you never get duplicate tray icons.

## Running automated tests

```powershell
.\.venv\Scripts\pytest
```
