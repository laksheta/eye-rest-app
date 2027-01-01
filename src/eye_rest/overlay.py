"""Calm full-screen dark break overlay spanning every connected monitor."""

from __future__ import annotations

from collections.abc import Callable
import time

from PySide6.QtCore import QEasingCurve, QObject, QPropertyAnimation, Qt, Signal
from PySide6.QtGui import QColor, QGuiApplication, QKeyEvent, QMouseEvent, QPainter, QScreen
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from eye_rest.gamepad import (
    XINPUT_GAMEPAD_ALL_BUTTONS_MASK,
    XINPUT_GAMEPAD_SKIP_MASK,
)
from eye_rest.timer import format_duration

GRACE_PERIOD_SECONDS = 1.0
_MODIFIER_KEYS = frozenset(
    {
        Qt.Key.Key_Shift,
        Qt.Key.Key_Control,
        Qt.Key.Key_Alt,
        Qt.Key.Key_AltGr,
        Qt.Key.Key_Meta,
    }
)


_SKIP_BUTTON_STYLE = """
QPushButton {
    background-color: rgba(255, 255, 255, 10);
    color: rgba(203, 213, 225, 165);
    border: 1px solid rgba(148, 163, 184, 38);
    border-radius: 14px;
    padding: 6px 18px;
    font-family: "Segoe UI", sans-serif;
    font-size: 12px;
}
QPushButton:hover {
    background-color: rgba(255, 255, 255, 22);
    color: #F8FAFC;
    border-color: rgba(148, 163, 184, 90);
}
"""

_CONTINUE_BUTTON_STYLE = """
QPushButton {
    background-color: #2A9D8F;
    color: #0B1215;
    border: 1px solid #2A9D8F;
    border-radius: 16px;
    padding: 10px 28px;
    font-family: "Segoe UI", sans-serif;
    font-size: 14px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #36B5A5;
    border-color: #36B5A5;
}
QPushButton:pressed {
    background-color: #21867A;
}
"""


class MonitorOverlay(QWidget):
    """Single-monitor dark overlay window."""

    skip_requested = Signal()
    dismiss_requested = Signal()

    def __init__(
        self,
        screen: QScreen,
        *,
        is_primary: bool,
        is_long_break: bool = False,
        grace_period_seconds: float = GRACE_PERIOD_SECONDS,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        super().__init__(None)
        self._screen = screen
        self._is_primary = is_primary
        self._is_long_break = is_long_break
        self._is_complete = False
        self._grace_period_seconds = grace_period_seconds
        self._clock = clock
        self._shown_at: float | None = None

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setAutoFillBackground(False)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self._countdown_label: QLabel | None = None
        self._cue_label: QLabel | None = None
        self._action_btn: QPushButton | None = None

        if is_primary:
            layout = QVBoxLayout(self)
            layout.setContentsMargins(48, 48, 48, 44)
            layout.setSpacing(14)

            layout.addStretch(2)

            self._countdown_label = QLabel("00:20", self)
            self._countdown_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._countdown_label.setStyleSheet(
                """
                color: #EEF2F7;
                font-family: "Segoe UI Light", "Segoe UI", sans-serif;
                font-size: 76px;
                font-weight: 300;
                letter-spacing: 2px;
                """
            )
            layout.addWidget(self._countdown_label)

            cue_text = (
                "Long break · Stand up, stretch & rest your eyes"
                if is_long_break
                else "Look ~6m away · Blink & relax your eyes"
            )
            self._cue_label = QLabel(cue_text, self)
            self._cue_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._cue_label.setStyleSheet(
                """
                color: #94A3B8;
                font-family: "Segoe UI", sans-serif;
                font-size: 18px;
                font-weight: 400;
                letter-spacing: 0.4px;
                """
            )
            layout.addWidget(self._cue_label)

            layout.addStretch(2)

            self._action_btn = QPushButton("Skip  (Esc)", self)
            self._action_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self._action_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self._action_btn.setStyleSheet(_SKIP_BUTTON_STYLE)
            self._action_btn.clicked.connect(self._on_action_clicked)
            layout.addWidget(self._action_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self._fade_anim = QPropertyAnimation(self, b"windowOpacity", self)
        self._fade_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def _on_action_clicked(self) -> None:
        if self._is_complete:
            self.dismiss_requested.emit()
        else:
            self.skip_requested.emit()

    def paintEvent(self, _event) -> None:  # noqa: N802 (Qt override)
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(14, 17, 22))
        painter.end()

    def is_in_grace_period(self) -> bool:
        """Return True while initial accidental inputs should be ignored."""
        if self._is_complete or self._shown_at is None:
            return False
        return (self._clock() - self._shown_at) < self._grace_period_seconds

    def mark_shown(self) -> None:
        """Record when the overlay became active for grace-period timing."""
        self._shown_at = self._clock()

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 (Qt override)
        if event.isAutoRepeat():
            event.accept()
            return
        if self._is_complete:
            if event.key() not in _MODIFIER_KEYS:
                self.dismiss_requested.emit()
                event.accept()
                return
        elif event.key() == Qt.Key.Key_Escape:
            if not self.is_in_grace_period():
                self.skip_requested.emit()
            event.accept()
            return
        super().keyPressEvent(event)

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802 (Qt override)
        if self._is_complete:
            self.dismiss_requested.emit()
            event.accept()
            return
        super().mousePressEvent(event)

    def update_countdown(self, remaining_seconds: int) -> None:
        if self._countdown_label is not None:
            self._countdown_label.setText(format_duration(remaining_seconds))

    def show_complete(self) -> None:
        """Keep the overlay visible and prompt the user to click Continue."""
        self._is_complete = True
        if self._countdown_label is not None:
            self._countdown_label.setText("00:00")
        if self._cue_label is not None:
            done_text = (
                "Long break complete · Press any key or click to resume"
                if self._is_long_break
                else "Break complete · Press any key or click to resume"
            )
            self._cue_label.setText(done_text)
            self._cue_label.setStyleSheet(
                """
                color: #CBD5E1;
                font-family: "Segoe UI", sans-serif;
                font-size: 18px;
                font-weight: 400;
                letter-spacing: 0.4px;
                """
            )
        if self._action_btn is not None:
            self._action_btn.setText("Continue")
            self._action_btn.setStyleSheet(_CONTINUE_BUTTON_STYLE)
        if self._is_primary:
            self.raise_()
            self.activateWindow()
            self.setFocus()

    def fade_in(self, target_opacity: float = 0.96, duration_ms: int = 350) -> None:
        self.mark_shown()
        self.setGeometry(self._screen.geometry())
        self.setWindowOpacity(0.0)
        self.show()
        if self.windowHandle() is not None:
            self.windowHandle().setScreen(self._screen)
        self.setGeometry(self._screen.geometry())
        self.raise_()
        if self._is_primary:
            self.activateWindow()
            self.setFocus()

        self._fade_anim.stop()
        self._fade_anim.setDuration(duration_ms)
        self._fade_anim.setStartValue(0.0)
        self._fade_anim.setEndValue(target_opacity)
        self._fade_anim.start()

    def fade_out_and_close(self, duration_ms: int = 220) -> None:
        self._fade_anim.stop()
        if not self.isVisible():
            self.close()
            self.deleteLater()
            return
        self._fade_anim.setDuration(duration_ms)
        self._fade_anim.setStartValue(self.windowOpacity())
        self._fade_anim.setEndValue(0.0)
        self._fade_anim.finished.connect(self._finish_close)
        self._fade_anim.start()

    def _finish_close(self) -> None:
        self.hide()
        self.close()
        self.deleteLater()


class MultiMonitorOverlayManager(QObject):
    """Creates, updates, and dismisses overlays across all connected displays."""

    skip_requested = Signal()
    dismiss_requested = Signal()

    def __init__(
        self,
        parent: QObject | None = None,
        *,
        grace_period_seconds: float = GRACE_PERIOD_SECONDS,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        super().__init__(parent)
        self._overlays: list[MonitorOverlay] = []
        self._is_complete = False
        self._grace_period_seconds = grace_period_seconds
        self._clock = clock
        self._opened_at: float | None = None

    @property
    def is_active(self) -> bool:
        return bool(self._overlays)

    def _is_in_grace_period(self) -> bool:
        if self._is_complete or self._opened_at is None:
            return False
        return (self._clock() - self._opened_at) < self._grace_period_seconds

    def handle_gamepad_buttons(self, button_mask: int) -> bool:
        """Handle newly pressed XInput buttons respecting grace period and phase."""
        if not self._overlays or not button_mask:
            return False
        if self._is_complete:
            if button_mask & XINPUT_GAMEPAD_ALL_BUTTONS_MASK:
                self.dismiss_requested.emit()
                return True
            return False
        if not self._is_in_grace_period() and (button_mask & XINPUT_GAMEPAD_SKIP_MASK):
            self.skip_requested.emit()
            return True
        return False

    def show_break(
        self, remaining_seconds: int, *, is_long_break: bool = False
    ) -> None:
        self.hide_break(immediate=True)
        self._is_complete = False
        self._opened_at = self._clock()
        primary = QGuiApplication.primaryScreen()
        screens = QGuiApplication.screens()
        if not screens and primary is not None:
            screens = [primary]

        for screen in screens:
            is_primary = screen == primary or (primary is None and not self._overlays)
            overlay = MonitorOverlay(
                screen,
                is_primary=is_primary,
                is_long_break=is_long_break,
                grace_period_seconds=self._grace_period_seconds,
                clock=self._clock,
            )
            overlay.update_countdown(remaining_seconds)
            overlay.skip_requested.connect(self.skip_requested.emit)
            overlay.dismiss_requested.connect(self.dismiss_requested.emit)
            overlay.fade_in()
            self._overlays.append(overlay)

    def update_countdown(self, remaining_seconds: int) -> None:
        for overlay in self._overlays:
            overlay.update_countdown(remaining_seconds)

    def show_break_complete(self) -> None:
        self._is_complete = True
        for overlay in self._overlays:
            overlay.show_complete()

    def hide_break(self, *, immediate: bool = False) -> None:
        self._is_complete = False
        self._opened_at = None
        overlays = self._overlays
        self._overlays = []
        for overlay in overlays:
            if immediate:
                overlay.hide()
                overlay.close()
                overlay.deleteLater()
            else:
                overlay.fade_out_and_close()
