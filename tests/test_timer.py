"""Unit tests for the continuous 20-20-20 timer state machine."""

from eye_rest.config import AppConfig
from eye_rest.timer import BreakKind, EyeRestTimer, TimerEvent, TimerPhase, format_duration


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

    # Final break tick -> emits BREAK_COMPLETED and waits in BREAK_DONE until clicked
    assert timer.tick(1) == [TimerEvent.BREAK_COMPLETED]
    assert timer.phase == TimerPhase.BREAK_DONE
    assert timer.remaining_seconds == 0
    assert timer.status_text() == "Break complete (click to continue)"

    # Stays in BREAK_DONE indefinitely until the user clicks Continue
    assert timer.tick(600) == []
    assert timer.phase == TimerPhase.BREAK_DONE

    # Clicking Continue dismisses the break and restarts full work cycle
    assert timer.dismiss_break() == [TimerEvent.BREAK_DISMISSED]
    assert timer.phase == TimerPhase.WORK
    assert timer.remaining_seconds == 20 * 60


def test_continuous_timer_never_auto_pauses() -> None:
    """Advancing through multiple full cycles without pausing never auto-pauses."""
    timer = EyeRestTimer(
        AppConfig(
            work_minutes=1,
            break_seconds=5,
            warning_seconds=5,
            long_break_enabled=False,
        )
    )
    events: list[TimerEvent] = []
    for _ in range(3):
        events.extend(timer.tick(60 + 5))
        assert timer.phase == TimerPhase.BREAK_DONE
        events.extend(timer.dismiss_break())
    assert TimerEvent.PAUSED not in events
    assert events.count(TimerEvent.ENTERED_BREAK) == 3
    assert events.count(TimerEvent.BREAK_COMPLETED) == 3
    assert events.count(TimerEvent.BREAK_DISMISSED) == 3
    assert timer.phase == TimerPhase.WORK


def test_two_tier_short_and_long_break_cycles() -> None:
    """Every 3rd cycle triggers a long break, then resets back to short breaks."""
    timer = EyeRestTimer(
        AppConfig(
            work_minutes=1,
            break_seconds=20,
            warning_seconds=10,
            long_break_enabled=True,
            long_break_every=3,
            long_break_minutes=5,
        )
    )

    # Cycle 1 -> short break (20s)
    assert timer.cycle_number == 1
    assert timer.next_break_kind == BreakKind.SHORT
    assert timer.status_text() == "Next break in 01:00"
    timer.tick(60)
    assert timer.phase == TimerPhase.BREAK
    assert timer.current_break_kind == BreakKind.SHORT
    assert timer.remaining_seconds == 20
    assert timer.status_text() == "Break: 00:20"
    timer.tick(20)
    assert timer.phase == TimerPhase.BREAK_DONE
    assert timer.dismiss_break() == [TimerEvent.BREAK_DISMISSED]

    # Cycle 2 -> short break (20s)
    assert timer.cycle_number == 2
    assert timer.next_break_kind == BreakKind.SHORT
    timer.tick(60)
    assert timer.current_break_kind == BreakKind.SHORT
    assert timer.remaining_seconds == 20
    timer.tick(20)
    assert timer.phase == TimerPhase.BREAK_DONE
    assert timer.dismiss_break() == [TimerEvent.BREAK_DISMISSED]

    # Cycle 3 -> long break (5m = 300s)
    assert timer.cycle_number == 3
    assert timer.next_break_kind == BreakKind.LONG
    assert timer.is_long_break is True
    assert timer.status_text() == "Long break in 01:00"

    # Warning before long break
    timer.tick(50)
    assert timer.phase == TimerPhase.WARNING
    assert timer.status_text() == "Long break in 10s"

    # Enter long break
    timer.tick(10)
    assert timer.phase == TimerPhase.BREAK
    assert timer.current_break_kind == BreakKind.LONG
    assert timer.remaining_seconds == 300
    assert timer.status_text() == "Long break: 05:00"

    # Completing long break waits in BREAK_DONE until dismissed, then resets to cycle 1
    assert timer.tick(300) == [TimerEvent.BREAK_COMPLETED]
    assert timer.phase == TimerPhase.BREAK_DONE
    assert timer.is_long_break is True
    assert timer.status_text() == "Long break complete (click to continue)"
    assert timer.dismiss_break() == [TimerEvent.BREAK_DISMISSED]
    assert timer.phase == TimerPhase.WORK
    assert timer.cycle_number == 1
    assert timer.next_break_kind == BreakKind.SHORT
    assert timer.is_long_break is False


def test_skipping_breaks_advances_and_resets_long_break_cycle() -> None:
    timer = EyeRestTimer(
        AppConfig(
            work_minutes=1,
            break_seconds=20,
            warning_seconds=0,
            long_break_enabled=True,
            long_break_every=2,
            long_break_minutes=5,
        )
    )
    # Cycle 1 short break skipped -> advances to cycle 2 (long break next)
    timer.take_break_now()
    assert timer.current_break_kind == BreakKind.SHORT
    assert timer.skip_break() == [TimerEvent.BREAK_SKIPPED]
    assert timer.cycle_number == 2
    assert timer.next_break_kind == BreakKind.LONG

    # Cycle 2 long break skipped -> resets to cycle 1
    timer.take_break_now()
    assert timer.current_break_kind == BreakKind.LONG
    assert timer.remaining_seconds == 300
    assert timer.skip_break() == [TimerEvent.BREAK_SKIPPED]
    assert timer.cycle_number == 1
    assert timer.next_break_kind == BreakKind.SHORT


def test_apply_config_updates_long_break_bounds_safely() -> None:
    timer = EyeRestTimer(
        AppConfig(
            work_minutes=1,
            break_seconds=20,
            warning_seconds=0,
            long_break_enabled=True,
            long_break_every=2,
            long_break_minutes=10,
        )
    )
    # Advance to cycle 2 and enter long break (600s)
    timer.take_break_now()
    timer.skip_break()
    timer.take_break_now()
    assert timer.current_break_kind == BreakKind.LONG
    assert timer.remaining_seconds == 600

    # Shortening long_break_minutes clamps active long break countdown
    timer.apply_config(
        AppConfig(
            work_minutes=1,
            break_seconds=20,
            warning_seconds=0,
            long_break_enabled=True,
            long_break_every=2,
            long_break_minutes=5,
        )
    )
    assert timer.remaining_seconds == 300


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


def test_dismiss_break_noop_outside_break_done_and_pause_from_break_done() -> None:
    timer = EyeRestTimer(AppConfig(work_minutes=1, break_seconds=5, warning_seconds=0))
    assert timer.dismiss_break() == []

    timer.take_break_now()
    assert timer.dismiss_break() == []

    timer.tick(5)
    assert timer.phase == TimerPhase.BREAK_DONE
    # Pausing out of BREAK_DONE resumes with a fresh work interval
    assert timer.pause(None) == [TimerEvent.PAUSED]
    assert timer.resume() == [TimerEvent.RESUMED]
    assert timer.phase == TimerPhase.WORK
    assert timer.remaining_seconds == 60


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
