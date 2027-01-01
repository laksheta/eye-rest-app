# Validation plan and results

[Project overview](../README.md)

## Next step / Blockers

- Run the 4 manual Windows desktop and multi-monitor checks below (`.\.venv\Scripts\pythonw.exe launch.pyw`) to verify live tray behavior, corner pill focus handling, multi-monitor overlay coverage, and chime/autostart persistence.

## First milestone

Minimal usable Windows background app running silently (no terminal window) with a continuous 20-20-20 timer, pre-break warning pill, full-screen dark overlay across all connected monitors, soft end-of-break chime, and saved local settings.

| Type | Check | Expected result | Actual result |
| --- | --- | --- | --- |
| Build | Editable install in `.venv` (`pip install -e ".[dev]"`) | Installs `PySide6`, `pytest`, and `eye-rest-app` with exit code 0 | **Passed** (2026-12-30, Windows 64-bit, Python 3.14.10, PySide6 6.12.1, pytest 9.2.0) |
| Build | Standalone executable (`.\scripts\build_exe.ps1`) | Produces single-file windowless `dist\EyeRestApp.exe` with embedded icon | **Passed** (2026-12-30, PyInstaller 6.22.3, `dist\EyeRestApp.exe`, 46 MB, exit code 0) |
| Software test | Timer state machine (work -> warning -> short/long break -> break_done wait-for-click -> work, two-tier cycle reset, skip/snooze `+5m`, timed pause `15m`/`30m`/`1h`, manual pause/resume, config save/load & legacy fallback, chime WAV synthesis, autostart command builder for venv & frozen `.exe`, XInput gamepad rising-edge detection, overlay grace period, any-key/click/gamepad complete exit) | Automated unit tests pass with 0 failures and no idle auto-pause | **Passed** (2027-01-01, `.\.venv\Scripts\pytest -v`: 29 passed in 0.25s) |
| Manual desktop check | Launch via silent launcher on Windows (`.\.venv\Scripts\pythonw.exe launch.pyw`) | System tray icon appears with remaining time and compact menu; no visible console window | **Passed** (2026-12-30, user-verified on dual-monitor Windows setup; Start Menu shortcut also installed via `scripts/install_shortcut.ps1`) |
| Manual desktop check | Pre-break warning pill (default 10s before break) | Floating corner pill appears on active cursor monitor; `+5m` delays lock and `Pause` stops countdown | Pending |
| Manual desktop check | Multi-monitor full-screen overlay lock, gamepad skip & effortless exit | Calm dark overlay fades in across all connected monitors; primary shows countdown + cue, secondary stays clean; after a 1s grace period, `Esc`, `Skip`, or XInput face/menu buttons (`A`/`B`/`X`/`Y`/`Start`/`Back`) unlock early; when countdown hits `00:00`, chime plays and any key, click, or gamepad button closes the overlay | Pending (re-verify gamepad skip, grace period, and click/any-key exit on live desktop) |
| Manual desktop check | End-of-break chime & Settings persistence | Soft chime plays when break finishes (respecting sound toggle), and modified settings + "Start with Windows" persist across restart | Pending |

When you run a check, record the date, setup, check type, and observed result. Keep build, software test, and manual desktop results separate so future sessions never depend on external chat history.
