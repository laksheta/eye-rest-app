"""Unit tests for persistent JSON configuration loading and saving."""

from pathlib import Path

from eye_rest.config import AppConfig, load_config, save_config


def test_load_missing_file_returns_defaults(tmp_path: Path) -> None:
    cfg = load_config(tmp_path / "missing.json")
    assert cfg == AppConfig(
        work_minutes=20,
        break_seconds=20,
        warning_seconds=10,
        sound_enabled=True,
        start_with_windows=False,
    )


def test_save_and_load_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "nested" / "config.json"
    original = AppConfig(
        work_minutes=25,
        break_seconds=30,
        warning_seconds=15,
        sound_enabled=False,
        start_with_windows=True,
    )
    save_config(original, path)
    loaded = load_config(path)
    assert loaded == original


def test_invalid_json_falls_back_to_defaults(tmp_path: Path) -> None:
    path = tmp_path / "corrupt.json"
    path.write_text("{not valid json", encoding="utf-8")
    assert load_config(path) == AppConfig()


def test_out_of_range_values_are_clamped(tmp_path: Path) -> None:
    path = tmp_path / "bounds.json"
    path.write_text(
        '{"work_minutes": 999, "break_seconds": 1, "warning_seconds": -5, "sound_enabled": "yes"}',
        encoding="utf-8",
    )
    loaded = load_config(path)
    assert loaded.work_minutes == 240
    assert loaded.break_seconds == 5
    assert loaded.warning_seconds == 0
    assert loaded.sound_enabled is True
