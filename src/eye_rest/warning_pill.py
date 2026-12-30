"""Minimal floating pre-break warning pill on the active monitor."""

from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt, Signal
from PySide6.QtGui import QCursor, QGuiApplication
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QWidget


class WarningPill(QWidget):
    """Non-intrusive corner bar shown shortly before a break starts."""

    snooze_requested = Signal()
    pause_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)

        container = QFrame(self)
        container.setObjectName("pillContainer")
        container.setStyleSheet(
            """
            #pillContainer {
                background-color: rgba(20, 24, 32, 238);
                border: 1px solid rgba(148, 163, 184, 55);
                border-radius: 18px;
            }
            QLabel {
                color: #E6EAF0;
                font-family: "Segoe UI", sans-serif;
                font-size: 13px;
                font-weight: 500;
                padding-left: 4px;
                padding-right: 6px;
            }
            QPushButton {
                background-color: rgba(255, 255, 255, 18);
                color: #CBD5E1;
                border: none;
                border-radius: 11px;
                padding: 4px 10px;
                font-family: "Segoe UI", sans-serif;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: rgba(79, 209, 197, 50);
                color: #F8FAFC;
            }
            QPushButton:pressed {
                background-color: rgba(79, 209, 197, 80);
            }
            """
        )

        pill_layout = QHBoxLayout(container)
        pill_layout.setContentsMargins(14, 8, 10, 8)
        pill_layout.setSpacing(8)

        self._label = QLabel("Break in 10s", container)
        pill_layout.addWidget(self._label)

        self._snooze_btn = QPushButton("+5m", container)
        self._snooze_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._snooze_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._snooze_btn.clicked.connect(self.snooze_requested.emit)
        pill_layout.addWidget(self._snooze_btn)

        self._pause_btn = QPushButton("Pause", container)
        self._pause_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._pause_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._pause_btn.clicked.connect(self.pause_requested.emit)
        pill_layout.addWidget(self._pause_btn)

        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(container)

        self._fade_anim = QPropertyAnimation(self, b"windowOpacity", self)
        self._fade_anim.setDuration(220)
        self._fade_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    def show_warning(
        self, remaining_seconds: int, *, is_long_break: bool = False
    ) -> None:
        self.update_countdown(remaining_seconds, is_long_break=is_long_break)
        self.adjustSize()
        self._position_on_active_screen()
        if not self.isVisible():
            self.setWindowOpacity(0.0)
            self.show()
            self._fade_anim.stop()
            self._fade_anim.setStartValue(0.0)
            self._fade_anim.setEndValue(1.0)
            self._fade_anim.start()

    def update_countdown(
        self, remaining_seconds: int, *, is_long_break: bool = False
    ) -> None:
        prefix = "Long break" if is_long_break else "Break"
        self._label.setText(f"{prefix} in {max(1, remaining_seconds)}s")
        self.adjustSize()
        self._position_on_active_screen()

    def hide_warning(self) -> None:
        self._fade_anim.stop()
        if self.isVisible():
            self.hide()

    def _position_on_active_screen(self) -> None:
        screen = QGuiApplication.screenAt(QCursor.pos())
        if screen is None:
            screen = QGuiApplication.primaryScreen()
        if screen is None:
            return
        avail = screen.availableGeometry()
        margin = 20
        x = avail.right() - self.width() - margin
        y = avail.bottom() - self.height() - margin
        self.move(x, y)
