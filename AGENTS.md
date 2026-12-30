# Agent instructions

- Keep the root `README.md` short. Open with a brief description, embed an overview visual from `visuals/` immediately after the intro (with descriptive alt text; caption concept visuals and mockups), summarize current **Status**, and link key files under **Project files**. Put detailed setup, design, or operating notes in `docs/` and link them from the root README.
- Keep detailed checks and measurements in [tests/README.md](tests/README.md). Record build, software test, and manual desktop/multi-monitor results separately with date, setup, and observed outcome. Report which checks you ran and which remain pending.
- Keep decisions, measurements, blockers, and next steps inside the repository so future sessions never depend on external chat history.
- When finishing a task or milestone, follow `.agents/skills/verify-and-ship/SKILL.md` to run applicable checks, update `tests/README.md` and `README.md`, commit cleanly, and push completed work to the configured remote.
- Keep Git commits focused on one coherent change. Start the subject with an imperative verb, keep the first line short, and omit the trailing period. Add a blank line and body only when reasoning or trade-offs need explanation.

## Project-specific notes

- **Stack / target:** Windows (multi-monitor setup). Preferred starter stack: Python 3.14 + PySide6, packaged with a silent launcher (no visible terminal window).
- **Run / build:** `python -m venv .venv; .\.venv\Scripts\python.exe -m pip install -e ".[dev]"` then run silently with `.\.venv\Scripts\pythonw.exe launch.pyw` (see [docs/usage.md](docs/usage.md)).
- **Test / verify:** `.\.venv\Scripts\pytest -v` (see [tests/README.md](tests/README.md)).
- **Constraints / gotchas:**
  - Keep the UI ultra-minimal and distraction-free.
  - Default schedule is 20 min work -> 20 sec break (20-20-20 rule), with configurable work/break/warning durations, sound on/off, and "Start with Windows" persisted to a local config file.
  - Continuous timer: do not auto-pause on idle; pause only when the user manually pauses.
  - Multi-monitor lock must cover every connected display (primary shows countdown + cue; secondary displays show a matching clean dark overlay), with a subtle Skip button and `Esc` bypass.
