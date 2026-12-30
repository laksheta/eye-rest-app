"""Unit tests for the continuous 20-20-20 timer state machine."""

from eye_rest.config import AppConfig
from eye_rest.timer import EyeRestTimer, TimerEvent, TimerPhase, format_duration


def test_default_20_20_20_cycle_work_warning_break_work() -> None:
    timer = EyeRestTimer(AppConfig())
    assert timer.phase == TimerPhase.WORK
    assert timer.remaining_seconds == 20 * 60

    # Tick down to 11s left -> still in WORK
    events = timer.tick(20 * 60 - 11)
    assert events == []
    assert timer.phase == TimerPhase.WORK
    assert timer.remaining_seconds == 11

    # Next tick reaches 10s -> enters WARNING
    events = timer.tick(1)
    assert events == [TimerEvent.ENTERED_WARNING]
    assert timer.phase == TimerPhase.WARNING
    assert timer.remaining_seconds == 10

    # Tick 9s -> still WARNING with 1s left
    assert timer.tick(9) == []
    assert timer.phase == TimerPhase.WARNING
    assert timer.remaining_seconds == 1

    # Next tick -> enters BREAK for 20s
    assert timer.tick(1) == [TimerEvent.ENTERED_BREAK]
    assert timer.phase == TimerPhase.BREAK
    assert timer.remaining_seconds == 20

    # Tick 19s -> still BREAK
    assert timer.tick(19) == []
    assert timer.phase == TimerPhase.BREAK
    assert timer.remaining_seconds == 1

    # Final break tick -> completes break and restarts full work cycle
    assert timer.tick(1) == [TimerEvent.BREAK_COMPLETED]
    assert timer.phase == TimerPhase.WORK
    assert timer.remaining_seconds == 20 * 60


def test_continuous_timer_never_auto_pauses() -> None:
    """Advancing through multiple full cycles without interaction never pauses."""
    timer = EyeRestTimer(AppConfig(work_minutes=1, break_seconds=5, warning_seconds=5))
    events = timer.tick(3 * (60 + 5))
    assert TimerEvent.PAUSED not in events
    assert events.count(TimerEvent.ENTERED_BREAK) == 3
    assert events.count(TimerEvent.BREAK_COMPLETED) == 3
    assert timer.phase == TimerPhase.WORK


def test_snooze_5m_from_warning_returns_to_work() -> None:
    timer = EyeRestTimer(AppConfig(work_minutes=1, break_seconds=20, warning_seconds=10))
    timer.tick(50)
    assert timer.phase == TimerPhase.WARNING
    assert timer.remaining_seconds == 10

    events = timer.snooze(5)
    assert events == [TimerEvent.SNOOZED]
    assert timer.phase == TimerPhase.WORK
    assert timer.remaining_seconds == 10 + 5 * 60


def test_timed_pauses_15m_30m_1h_auto_resume() -> None:
    for minutes in (15, 30, 60):
        timer = EyeRestTimer(AppConfig(work_minutes=20, break_seconds=20, warning_seconds=10))
        timer.tick(300)  # 15m left in work
        assert timer.remaining_seconds == 900

        assert timer.pause(minutes) == [TimerEvent.PAUSED]
        assert timer.phase == TimerPhase.PAUSED
        assert timer.pause_remaining_seconds == minutes * 60

        # Still paused 1 second before expiry
        assert timer.tick(minutes * 60 - 1) == []
        assert timer.phase == TimerPhase.PAUSED
        assert timer.pause_remaining_seconds == 1

        # Resumes automatically on the final second with saved work time
        assert timer.tick(1) == [TimerEvent.RESUMED]
        assert timer.phase == TimerPhase.WORK
        assert timer.remaining_seconds == 900
        assert timer.pause_remaining_seconds is None


def test_manual_indefinite_pause_and_resume() -> None:
    timer = EyeRestTimer(AppConfig(work_minutes=20, break_seconds=20, warning_seconds=10))
    timer.tick(120)
    assert timer.pause(None) == [TimerEvent.PAUSED]
    assert timer.phase == TimerPhase.PAUSED
    assert timer.pause_remaining_seconds is None

    # Stays paused indefinitely
    assert timer.tick(7200) == []
    assert timer.phase == TimerPhase.PAUSED

    # Manual resume restores saved work time
    assert timer.resume() == [TimerEvent.RESUMED]
    assert timer.phase == TimerPhase.WORK
    assert timer.remaining_seconds == 20 * 60 - 120


def test_pause_during_warning_resumes_fresh_work_interval() -> None:
    timer = EyeRestTimer(AppConfig(work_minutes=1, break_seconds=20, warning_seconds=10))
    timer.tick(55)
    assert timer.phase == TimerPhase.WARNING

    timer.pause(None)
    timer.resume()
    assert timer.phase == TimerPhase.WORK
    assert timer.remaining_seconds == 60


def test_take_break_now_and_skip_break() -> None:
    timer = EyeRestTimer(AppConfig(work_minutes=20, break_seconds=20, warning_seconds=10))
    assert timer.take_break_now() == [TimerEvent.ENTERED_BREAK]
    assert timer.phase == TimerPhase.BREAK
    assert timer.remaining_seconds == 20

    # Skipping exits break immediately without emitting BREAK_COMPLETED
    events = timer.skip_break()
    assert events == [TimerEvent.BREAK_SKIPPED]
    assert TimerEvent.BREAK_COMPLETED not in events
    assert timer.phase == TimerPhase.WORK
    assert timer.remaining_seconds == 20 * 60


def test_warning_disabled_when_zero() -> None:
    timer = EyeRestTimer(AppConfig(work_minutes=1, break_seconds=10, warning_seconds=0))
    events = timer.tick(60)
    assert events == [TimerEvent.ENTERED_BREAK]
    assert timer.phase == TimerPhase.BREAK


def test_apply_config_clamps_active_countdown() -> None:
    timer = EyeRestTimer(AppConfig(work_minutes=20, break_seconds=20, warning_seconds=10))
    timer.apply_config(AppConfig(work_minutes=5, break_seconds=15, warning_seconds=10))
    assert timer.remaining_seconds == 5 * 60


def test_format_duration() -> None:
    assert format_duration(0) == "00:00"
    assert format_duration(20) == "00:20"
    assert format_duration(125) == "02:05"
    assert format_duration(3661) == "1:01:01"
