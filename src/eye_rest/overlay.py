"""Calm full-screen dark break overlay spanning every connected monitor."""

from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QObject, QPropertyAnimation, Qt, Signal
from PySide6.QtGui import QColor, QGuiApplication, QKeyEvent, QPainter, QScreen
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from eye_rest.timer import format_duration


class MonitorOverlay(QWidget):
    """Single-monitor dark overlay window."""

    skip_requested = Signal()

    def __init__(
        self,
        screen: QScreen,
        *,
        is_primary: bool,
        is_long_break: bool = False,
    ) -> None:
        super().__init__(None)
        self._screen = screen
        self._is_primary = is_primary
        self._is_long_break = is_long_break

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setAutoFillBackground(False)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self._countdown_label: QLabel | None = None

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
            cue = QLabel(cue_text, self)
            cue.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cue.setStyleSheet(
                """
                color: #94A3B8;
                font-family: "Segoe UI", sans-serif;
                font-size: 18px;
                font-weight: 400;
                letter-spacing: 0.4px;
                """
            )
            layout.addWidget(cue)

            layout.addStretch(2)

            skip_btn = QPushButton("Skip  (Esc)", self)
            skip_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            skip_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            skip_btn.setStyleSheet(
                """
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
            )
            skip_btn.clicked.connect(self.skip_requested.emit)
            layout.addWidget(skip_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self._fade_anim = QPropertyAnimation(self, b"windowOpacity", self)
        self._fade_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def paintEvent(self, _event) -> None:  # noqa: N802 (Qt override)
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(14, 17, 22))
        painter.end()

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 (Qt override)
        if event.key() == Qt.Key.Key_Escape:
            self.skip_requested.emit()
            event.accept()
            return
        super().keyPressEvent(event)

    def update_countdown(self, remaining_seconds: int) -> None:
        if self._countdown_label is not None:
            self._countdown_label.setText(format_duration(remaining_seconds))

    def fade_in(self, target_opacity: float = 0.96, duration_ms: int = 350) -> None:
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

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._overlays: list[MonitorOverlay] = []

    @property
    def is_active(self) -> bool:
        return bool(self._overlays)

    def show_break(
        self, remaining_seconds: int, *, is_long_break: bool = False
    ) -> None:
        self.hide_break(immediate=True)
        primary = QGuiApplication.primaryScreen()
        screens = QGuiApplication.screens()
        if not screens and primary is not None:
            screens = [primary]

        for screen in screens:
            is_primary = screen == primary or (primary is None and not self._overlays)
            overlay = MonitorOverlay(
                screen, is_primary=is_primary, is_long_break=is_long_break
            )
            overlay.update_countdown(remaining_seconds)
            overlay.skip_requested.connect(self.skip_requested.emit)
            overlay.fade_in()
            self._overlays.append(overlay)

    def update_countdown(self, remaining_seconds: int) -> None:
        for overlay in self._overlays:
            overlay.update_countdown(remaining_seconds)

    def hide_break(self, *, immediate: bool = False) -> None:
        overlays = self._overlays
        self._overlays = []
        for overlay in overlays:
            if immediate:
                overlay.hide()
                overlay.close()
                overlay.deleteLater()
            else:
                overlay.fade_out_and_close()
