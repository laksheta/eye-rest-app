# Project Brief: Minimal Multi-Monitor Eye-Rest App (Windows)

[Project overview](../README.md)

## Goal

Build an ultra-minimal Windows background app that interrupts screen work to rest the user's eyes and help prevent myopia (*nearsightedness*) from worsening. Keep the UI clean and distraction-free.

## Timer & Behavior

- **Evidence-based default:** **20 min work -> 20 sec break** (20-20-20 rule, backed by *Talens-Estarelles et al., 2023* and *Johnson & Rosenfield, 2023*).
- **Flexible:** Work duration, break duration, pre-break warning time, sound on/off, and "Start with Windows" are all configurable in a minimal Settings window and saved to a local config file.
- **Continuous timer:** Keep running even when away from the desk (no idle auto-pause) unless manually paused.

## Core User Flow

1. **System Tray App** *(runs quietly in the bottom-right Windows taskbar)*:
   - Displays time remaining.
   - Compact menu: **Pause** (`15m` / `30m` / `1h` / `Until resumed`), **Take Break Now**, **Settings**, **Quit**.
2. **Pre-Break Warning Pill** *(default 10s before lock)*:
   - Small floating bar in the corner of the primary monitor.
   - Quick **+5m** (snooze) and **Pause** buttons to delay or stop the lock before it triggers.
3. **Multi-Monitor Full-Screen Lock:**
   - Smoothly fades a calm, minimal dark overlay *(full-screen layer on top of all apps)* across **every connected monitor**:
     - **Primary monitor:** Clean countdown + short cue (*"Look ~6m away · Relax your eyes"*).
     - **Secondary monitor(s):** Clean matching dark screen with no clutter.
   - **Bypass:** Subtle **Skip** button and `Esc` key to exit immediately if needed.
4. **End-of-Break Chime:**
   - Plays a soft audio cue when the break ends and unlocks the screens so the user does not need to stare at the countdown.

## Tech Notes

- **Target OS:** Windows (multi-monitor setup).
- **Tech stack:** Agent's choice (e.g., **Python + PySide6**, since Python 3.14 is already installed), packaged with a silent launcher *(no visible terminal window)*.
