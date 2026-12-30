# Setup & Usage

[Project overview](../README.md)

## Option 1: Standalone Windows `.exe` (no Python required)

Download **`EyeRestApp.exe`** from the [GitHub Releases](https://github.com/laksheta/eye-rest-app/releases) page and double-click it to run silently in the Windows system tray.

To enable auto-start on login, right-click the tray icon → **Settings** → check **Start with Windows** → **Save**.

### Building `EyeRestApp.exe` yourself (reproducible)

From the repository root in PowerShell (after first-time Python setup below):

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_exe.ps1
```

This installs PyInstaller into `.venv` if needed, renders the `.ico` icon, and outputs a single-file, windowless executable at `dist\EyeRestApp.exe`.

---

## Option 2: Python `.venv` + Start Menu shortcut (recommended for local dev)

Best if you plan to edit or pull updates regularly: instant startup, zero antivirus false positives, and no rebuild step.

### Requirements

- Windows 10/11 (single or multi-monitor setup)
- Python 3.12+ (tested on Python 3.14)

### First-time setup

From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

### Install Start Menu shortcut (no terminal needed)

Install a **Windows Start Menu shortcut** (with the app's icon) so you can press the Windows key, type **Eye Rest App**, and launch silently with no terminal window:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_shortcut.ps1
```

Pass `-Desktop` to also create a Desktop shortcut. To launch automatically whenever you log in, right-click the tray icon → **Settings** → check **Start with Windows** (writes a per-user entry under `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`).

### Manual launch from PowerShell

```powershell
.\.venv\Scripts\pythonw.exe launch.pyw
```

## Controls & behavior

- **Two-tier break schedule:** Runs a continuous loop of short 20-20-20 microbreaks (default **20 min work → 20 sec break**) plus periodic long breaks (default **5 min every 3 cycles**, i.e., hourly). You can adjust intervals (e.g., **15 min every 6 cycles** for the AOA 2-hour rule) or disable long breaks in **Settings** (see [Research & references](research.md)).
- **System tray icon:** Hover to view remaining time (shows whether the upcoming pause is a short break or a long break); right-click for **Pause** (`15m` / `30m` / `1h` / `Until resumed`), **Take Break Now**, **Settings**, and **Quit**; double-click to open **Settings**.
- **Pre-break warning pill:** Appears in the bottom-right corner of whichever monitor currently has your mouse cursor (default 10 seconds before lock, displaying `"Break in 10s"` or `"Long break in 10s"`) with **+5m** (snooze) and **Pause** buttons without stealing keyboard focus.
- **Multi-monitor break overlay:** Covers every connected monitor with a calm dark screen. The primary monitor shows the countdown, a tailored cue (*"Look ~6m away · Blink & relax your eyes"* for short breaks, or *"Long break · Stand up, stretch & rest your eyes"* for long breaks), and a subtle **Skip (Esc)** button; secondary monitors stay clean. When the countdown reaches `00:00`, the soft chime plays and the overlay stays on screen with a highlighted **Continue** button until you click it (or press `Enter` / `Space` / `Esc`) so you never miss the end of a break. Press `Esc` or click **Skip** during an active break to unlock early.
- **Settings file:** Stored automatically at `%APPDATA%\EyeRestApp\config.json`.
- **Single-instance guard:** Launching the app a second time exits quietly so you never get duplicate tray icons.

## Running automated tests

```powershell
.\.venv\Scripts\pytest
```
