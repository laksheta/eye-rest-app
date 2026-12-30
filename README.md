# Eye Rest App

An ultra-minimal Windows background app that interrupts screen work across all connected monitors to rest your eyes and help reduce digital eye strain using a two-tier evidence-based schedule: **20-20-20 microbreaks** (20 min work → 20 sec break) paired with periodic **long breaks** (default 5 min every 3 cycles / hourly, configurable to 15 min every 2 hours).

![Rendered capture of Eye Rest App's short and long break overlays, pre-break warning pill, and Settings window](visuals/overview.png)

## Status

**v0.1.0 released** (unreleased updates on `main`) — Windows multi-monitor app verified (Python 3.14 + PySide6). Editable install, standalone `EyeRestApp.exe` PyInstaller build, and all 23 automated unit tests pass; latest updates add click-to-continue break exit and active-monitor warning pill targeting (see [tests/README.md](tests/README.md)).

- **Option 1 — Standalone `.exe` (no Python required):** Download `EyeRestApp.exe` from [Releases (`v0.1.0`)](https://github.com/laksheta/eye-rest-app/releases/tag/v0.1.0) or build it locally with `.\scripts\build_exe.ps1`.
- **Option 2 — Python `.venv` + Start Menu shortcut (instant launch, auto-updates from source):** Run `.\scripts\install_shortcut.ps1` after setup (see [Setup & usage](docs/usage.md)).

## Research & references

The default schedule follows optometry and occupational ergonomics guidelines (full summary and clinical notes in [docs/research.md](docs/research.md)):

- [American Optometric Association (AOA) — Computer Vision Syndrome](https://www.aoa.org/healthy-eyes/eye-and-vision-conditions/computer-vision-syndrome) *(20-20-20 rule + 15-min rest every 2 hours)*
- [American Academy of Ophthalmology (AAO) — Computers, Digital Devices & Eye Strain](https://www.aao.org/eye-health/tips-prevention/computer-usage) *(20-20-20 rule & blink-rate guidance)*
- [OSHA — Computer Workstations eTool](https://www.osha.gov/etools/computer-workstations) & [NIOSH / CDC — Ergonomics](https://www.cdc.gov/niosh/ergonomics/) *(5-min hourly breaks without productivity loss)*
- [Talens-Estarelles et al. (2023) — Testing the 20-20-20 rule (*Contact Lens & Anterior Eye*)](https://doi.org/10.1016/j.clae.2022.101744)

## Project files

- [Project brief](docs/brief.md)
- [Setup & usage](docs/usage.md)
- [Research & clinical references](docs/research.md)
- [Validation plan and results](tests/README.md)

---

**Created by** kl · [krishnalaksheta@gmail.com](mailto:krishnalaksheta@gmail.com)  
**Generated with** AI: Antigravity (Google)
