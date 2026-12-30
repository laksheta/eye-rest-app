# Validation plan and results

[Project overview](../README.md)

## Next step / Blockers

- Implement the first working Windows prototype (system tray timer, pre-break warning pill, multi-monitor overlay lock, end-of-break chime, and persistent settings) and run the checks below.

## First milestone

Minimal usable Windows background app running silently (no terminal window) with a continuous 20-20-20 timer, pre-break warning pill, full-screen dark overlay across all connected monitors, soft end-of-break chime, and saved local settings.

| Type | Check | Expected result | Actual result |
| --- | --- | --- | --- |
| Software test | Timer state machine (work -> warning -> break -> work, snooze `+5m`, timed pause `15m`/`30m`/`1h`, manual pause/resume, config save/load) | Automated unit tests pass with 0 failures and no idle auto-pause | Pending |
| Manual desktop check | Launch via silent launcher on Windows | System tray icon appears with remaining time and compact menu; no visible console window | Pending |
| Manual desktop check | Pre-break warning pill (default 10s before break) | Floating corner pill appears on primary monitor; `+5m` delays lock and `Pause` stops countdown | Pending |
| Manual desktop check | Multi-monitor full-screen overlay lock | Calm dark overlay fades in across all connected monitors; primary shows countdown + cue, secondary stays clean; `Esc` and `Skip` immediately unlock | Pending |
| Manual desktop check | End-of-break chime & Settings persistence | Soft chime plays when break finishes (respecting sound toggle), screens unlock, and modified settings + "Start with Windows" persist across restart | Pending |

When you run a check, record the date, setup, check type, and observed result. Keep build, software test, and manual desktop results separate so future sessions never depend on external chat history.
