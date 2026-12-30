"""Persistent JSON configuration for Eye Rest App."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

APP_DIR_NAME = "EyeRestApp"
CONFIG_FILENAME = "config.json"

MIN_WORK_MINUTES = 1
MAX_WORK_MINUTES = 240
MIN_BREAK_SECONDS = 5
MAX_BREAK_SECONDS = 600
MIN_WARNING_SECONDS = 0
MAX_WARNING_SECONDS = 120
MIN_LONG_BREAK_EVERY = 2
MAX_LONG_BREAK_EVERY = 24
MIN_LONG_BREAK_MINUTES = 1
MAX_LONG_BREAK_MINUTES = 60


def _clamp_int(value: Any, default: int, minimum: int, maximum: int) -> int:
    if isinstance(value, bool):
        return default
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return default
    return max(minimum, min(maximum, parsed))


def _coerce_bool(value: Any, default: bool) -> bool:
    if isinstance(value, bool):
        return value
    return default


@dataclass
class AppConfig:
    """User-configurable settings with evidence-based 20-20-20 + long-break defaults."""

    work_minutes: int = 20
    break_seconds: int = 20
    warning_seconds: int = 10
    long_break_enabled: bool = True
    long_break_every: int = 3
    long_break_minutes: int = 5
    sound_enabled: bool = True
    start_with_windows: bool = False

    def normalized(self) -> AppConfig:
        """Return a copy with every field clamped to safe bounds."""
        work_minutes = _clamp_int(
            self.work_minutes, 20, MIN_WORK_MINUTES, MAX_WORK_MINUTES
        )
        break_seconds = _clamp_int(
            self.break_seconds, 20, MIN_BREAK_SECONDS, MAX_BREAK_SECONDS
        )
        warning_seconds = _clamp_int(
            self.warning_seconds, 10, MIN_WARNING_SECONDS, MAX_WARNING_SECONDS
        )
        long_break_every = _clamp_int(
            self.long_break_every, 3, MIN_LONG_BREAK_EVERY, MAX_LONG_BREAK_EVERY
        )
        long_break_minutes = _clamp_int(
            self.long_break_minutes, 5, MIN_LONG_BREAK_MINUTES, MAX_LONG_BREAK_MINUTES
        )
        return AppConfig(
            work_minutes=work_minutes,
            break_seconds=break_seconds,
            warning_seconds=warning_seconds,
            long_break_enabled=_coerce_bool(self.long_break_enabled, True),
            long_break_every=long_break_every,
            long_break_minutes=long_break_minutes,
            sound_enabled=_coerce_bool(self.sound_enabled, True),
            start_with_windows=_coerce_bool(self.start_with_windows, False),
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AppConfig:
        defaults = cls()
        return cls(
            work_minutes=_clamp_int(
                data.get("work_minutes", defaults.work_minutes),
                defaults.work_minutes,
                MIN_WORK_MINUTES,
                MAX_WORK_MINUTES,
            ),
            break_seconds=_clamp_int(
                data.get("break_seconds", defaults.break_seconds),
                defaults.break_seconds,
                MIN_BREAK_SECONDS,
                MAX_BREAK_SECONDS,
            ),
            warning_seconds=_clamp_int(
                data.get("warning_seconds", defaults.warning_seconds),
                defaults.warning_seconds,
                MIN_WARNING_SECONDS,
                MAX_WARNING_SECONDS,
            ),
            long_break_enabled=_coerce_bool(
                data.get("long_break_enabled", defaults.long_break_enabled),
                defaults.long_break_enabled,
            ),
            long_break_every=_clamp_int(
                data.get("long_break_every", defaults.long_break_every),
                defaults.long_break_every,
                MIN_LONG_BREAK_EVERY,
                MAX_LONG_BREAK_EVERY,
            ),
            long_break_minutes=_clamp_int(
                data.get("long_break_minutes", defaults.long_break_minutes),
                defaults.long_break_minutes,
                MIN_LONG_BREAK_MINUTES,
                MAX_LONG_BREAK_MINUTES,
            ),
            sound_enabled=_coerce_bool(
                data.get("sound_enabled", defaults.sound_enabled),
                defaults.sound_enabled,
            ),
            start_with_windows=_coerce_bool(
                data.get("start_with_windows", defaults.start_with_windows),
                defaults.start_with_windows,
            ),
        )


def default_config_path() -> Path:
    """Return the standard per-user Windows config path."""
    appdata = os.environ.get("APPDATA")
    base = Path(appdata) if appdata else Path.home() / "AppData" / "Roaming"
    return base / APP_DIR_NAME / CONFIG_FILENAME


def load_config(path: Path | None = None) -> AppConfig:
    """Load config from disk, falling back cleanly to defaults on error."""
    target = path or default_config_path()
    if not target.exists():
        return AppConfig()
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return AppConfig()
    if not isinstance(raw, dict):
        return AppConfig()
    return AppConfig.from_dict(raw)


def save_config(config: AppConfig, path: Path | None = None) -> Path:
    """Persist normalized config atomically to disk."""
    target = path or default_config_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    normalized = config.normalized()
    tmp_path = target.with_suffix(".json.tmp")
    tmp_path.write_text(
        json.dumps(asdict(normalized), indent=2) + "\n",
        encoding="utf-8",
    )
    tmp_path.replace(target)
    return target
