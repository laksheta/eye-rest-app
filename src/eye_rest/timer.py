"""Continuous 20-20-20 timer state machine (no idle auto-pause)."""

from __future__ import annotations

from enum import Enum

from eye_rest.config import AppConfig


class TimerPhase(Enum):
    WORK = "work"
    WARNING = "warning"
    BREAK = "break"
    PAUSED = "paused"


class TimerEvent(Enum):
    ENTERED_WARNING = "entered_warning"
    ENTERED_BREAK = "entered_break"
    BREAK_COMPLETED = "break_completed"
    BREAK_SKIPPED = "break_skipped"
    PAUSED = "paused"
    RESUMED = "resumed"
    SNOOZED = "snoozed"


def format_duration(seconds: int) -> str:
    """Format seconds as MM:SS (or H:MM:SS when >= 1 hour)."""
    clamped = max(0, int(seconds))
    hours, rem = divmod(clamped, 3600)
    minutes, secs = divmod(rem, 60)
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


class EyeRestTimer:
    """Pure-Python continuous timer driving the tray, warning pill, and lock overlay.

    The timer intentionally never pauses on user inactivity; it only pauses
    when the user explicitly requests a timed or indefinite pause.
    """

    def __init__(self, config: AppConfig | None = None) -> None:
        self._config = (config or AppConfig()).normalized()
        self.phase: TimerPhase = TimerPhase.WORK
        self.remaining_seconds: int = self.work_seconds
        self.pause_remaining_seconds: int | None = None
        self._resume_work_seconds: int = self.work_seconds

    @property
    def config(self) -> AppConfig:
        return self._config

    @property
    def work_seconds(self) -> int:
        return self._config.work_minutes * 60

    @property
    def break_seconds(self) -> int:
        return self._config.break_seconds

    @property
    def effective_warning_seconds(self) -> int:
        """Warning window capped below total work duration."""
        return min(self._config.warning_seconds, max(0, self.work_seconds - 1))

    def apply_config(self, config: AppConfig) -> None:
        """Update timer durations without interrupting an active session."""
        self._config = config.normalized()
        if self.phase in (TimerPhase.WORK, TimerPhase.WARNING):
            if self.remaining_seconds > self.work_seconds:
                self.remaining_seconds = self.work_seconds
            if (
                self.phase == TimerPhase.WORK
                and self.effective_warning_seconds > 0
                and self.remaining_seconds <= self.effective_warning_seconds
            ):
                self.phase = TimerPhase.WARNING
            elif (
                self.phase == TimerPhase.WARNING
                and (
                    self.effective_warning_seconds == 0
                    or self.remaining_seconds > self.effective_warning_seconds
                )
            ):
                self.phase = TimerPhase.WORK
        elif self.phase == TimerPhase.BREAK:
            if self.remaining_seconds > self.break_seconds:
                self.remaining_seconds = self.break_seconds
        elif self.phase == TimerPhase.PAUSED:
            if self._resume_work_seconds > self.work_seconds:
                self._resume_work_seconds = self.work_seconds

    def tick(self, elapsed_seconds: int = 1) -> list[TimerEvent]:
        """Advance the timer by elapsed_seconds and return emitted events."""
        if elapsed_seconds <= 0:
            return []

        events: list[TimerEvent] = []
        for _ in range(elapsed_seconds):
            events.extend(self._tick_one_second())
        return events

    def _tick_one_second(self) -> list[TimerEvent]:
        if self.phase == TimerPhase.PAUSED:
            if self.pause_remaining_seconds is None:
                return []
            self.pause_remaining_seconds -= 1
            if self.pause_remaining_seconds <= 0:
                return self.resume()
            return []

        if self.phase == TimerPhase.WORK:
            self.remaining_seconds -= 1
            if self.remaining_seconds <= 0:
                self.phase = TimerPhase.BREAK
                self.remaining_seconds = self.break_seconds
                return [TimerEvent.ENTERED_BREAK]
            if (
                self.effective_warning_seconds > 0
                and self.remaining_seconds <= self.effective_warning_seconds
            ):
                self.phase = TimerPhase.WARNING
                return [TimerEvent.ENTERED_WARNING]
            return []

        if self.phase == TimerPhase.WARNING:
            self.remaining_seconds -= 1
            if self.remaining_seconds <= 0:
                self.phase = TimerPhase.BREAK
                self.remaining_seconds = self.break_seconds
                return [TimerEvent.ENTERED_BREAK]
            return []

        if self.phase == TimerPhase.BREAK:
            self.remaining_seconds -= 1
            if self.remaining_seconds <= 0:
                self.phase = TimerPhase.WORK
                self.remaining_seconds = self.work_seconds
                return [TimerEvent.BREAK_COMPLETED]
            return []

        return []

    def snooze(self, minutes: int = 5) -> list[TimerEvent]:
        """Delay the upcoming break by `minutes` (default +5m)."""
        if minutes <= 0:
            return []
        if self.phase not in (TimerPhase.WORK, TimerPhase.WARNING):
            return []
        self.remaining_seconds += minutes * 60
        if self.remaining_seconds > self.effective_warning_seconds:
            self.phase = TimerPhase.WORK
        return [TimerEvent.SNOOZED]

    def pause(self, minutes: int | None = None) -> list[TimerEvent]:
        """Pause the timer for `minutes`, or indefinitely when minutes is None."""
        if self.phase == TimerPhase.WORK:
            self._resume_work_seconds = max(1, self.remaining_seconds)
        elif self.phase in (TimerPhase.WARNING, TimerPhase.BREAK):
            # Start a fresh work interval after pausing out of a warning or break
            # so resuming does not immediately lock the screen again.
            self._resume_work_seconds = self.work_seconds
        # If already paused, preserve the previously saved _resume_work_seconds.

        self.phase = TimerPhase.PAUSED
        self.pause_remaining_seconds = minutes * 60 if minutes is not None else None
        return [TimerEvent.PAUSED]

    def resume(self) -> list[TimerEvent]:
        """Resume from a paused state."""
        if self.phase != TimerPhase.PAUSED:
            return []
        self.pause_remaining_seconds = None
        self.remaining_seconds = max(1, self._resume_work_seconds)
        if (
            self.effective_warning_seconds > 0
            and self.remaining_seconds <= self.effective_warning_seconds
        ):
            self.phase = TimerPhase.WARNING
            return [TimerEvent.RESUMED, TimerEvent.ENTERED_WARNING]
        self.phase = TimerPhase.WORK
        return [TimerEvent.RESUMED]

    def take_break_now(self) -> list[TimerEvent]:
        """Immediately start a break from any state."""
        self.pause_remaining_seconds = None
        self.phase = TimerPhase.BREAK
        self.remaining_seconds = self.break_seconds
        return [TimerEvent.ENTERED_BREAK]

    def skip_break(self) -> list[TimerEvent]:
        """Exit an active break early and begin a fresh work interval."""
        if self.phase != TimerPhase.BREAK:
            return []
        self.phase = TimerPhase.WORK
        self.remaining_seconds = self.work_seconds
        return [TimerEvent.BREAK_SKIPPED]

    def status_text(self) -> str:
        """Human-readable status string for tray tooltip and menu header."""
        if self.phase == TimerPhase.PAUSED:
            if self.pause_remaining_seconds is None:
                return "Paused (until resumed)"
            return f"Paused ({format_duration(self.pause_remaining_seconds)} left)"
        if self.phase == TimerPhase.BREAK:
            return f"Break: {format_duration(self.remaining_seconds)}"
        if self.phase == TimerPhase.WARNING:
            return f"Break in {self.remaining_seconds}s"
        return f"Next break in {format_duration(self.remaining_seconds)}"
