"""Unit tests for chime synthesis and autostart command building."""

import io
import wave
from pathlib import Path

from eye_rest.autostart import build_launch_command
from eye_rest.sound import build_soft_chime_wav, play_end_chime


def test_soft_chime_wav_is_valid_pcm() -> None:
    wav_bytes = build_soft_chime_wav()
    with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2
        assert wf.getframerate() == 44100
        assert wf.getnframes() > 20000


def test_play_end_chime_respects_disabled_flag() -> None:
    assert play_end_chime(enabled=False) is False


def test_build_launch_command_quotes_paths(tmp_path: Path) -> None:
    launcher = tmp_path / "launch.pyw"
    cmd = build_launch_command(launcher)
    assert str(launcher) in cmd
    assert cmd.startswith('"')
    assert cmd.endswith('"')


def test_build_launch_command_frozen_exe(monkeypatch) -> None:
    import sys

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", r"C:\Apps\EyeRestApp.exe")
    assert build_launch_command() == r'"C:\Apps\EyeRestApp.exe"'
