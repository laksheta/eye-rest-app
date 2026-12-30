"""System tray icon and compact context menu."""

from __future__ import annotations

from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from eye_rest.icon import create_app_icon
from eye_rest.timer import TimerPhase


class TrayController(QObject):
    """Manages the Windows system tray icon, tooltip, and compact menu."""

    pause_requested = Signal(object)  # int minutes or None (until resumed)
    resume_requested = Signal()
    take_break_requested = Signal()
    settings_requested = Signal()
    quit_requested = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._active_icon = create_app_icon(paused=False)
        self._paused_icon = create_app_icon(paused=True)
        self._is_paused = False

        self._tray = QSystemTrayIcon(self._active_icon, self)
        self._menu = QMenu()

        self._status_action = QAction("Next break in 20:00", self._menu)
        self._status_action.setEnabled(False)
        self._menu.addAction(self._status_action)
        self._menu.addSeparator()

        self._resume_action = QAction("Resume", self._menu)
        self._resume_action.setVisible(False)
        self._resume_action.triggered.connect(self.resume_requested.emit)
        self._menu.addAction(self._resume_action)

        self._pause_menu = self._menu.addMenu("Pause")
        for label, minutes in (
            ("15 minutes", 15),
            ("30 minutes", 30),
            ("1 hour", 60),
            ("Until resumed", None),
        ):
            action = QAction(label, self._pause_menu)
            action.triggered.connect(
                lambda _checked=False, m=minutes: self.pause_requested.emit(m)
            )
            self._pause_menu.addAction(action)

        self._take_break_action = QAction("Take Break Now", self._menu)
        self._take_break_action.triggered.connect(self.take_break_requested.emit)
        self._menu.addAction(self._take_break_action)

        self._settings_action = QAction("Settings", self._menu)
        self._settings_action.triggered.connect(self.settings_requested.emit)
        self._menu.addAction(self._settings_action)

        self._menu.addSeparator()

        self._quit_action = QAction("Quit", self._menu)
        self._quit_action.triggered.connect(self.quit_requested.emit)
        self._menu.addAction(self._quit_action)

        self._tray.setContextMenu(self._menu)
        self._tray.activated.connect(self._on_activated)

    def show(self) -> None:
        self._tray.show()

    def hide(self) -> None:
        self._tray.hide()

    def update_status(self, phase: TimerPhase, status_text: str) -> None:
        self._status_action.setText(status_text)
        self._tray.setToolTip(f"Eye Rest — {status_text}")

        paused = phase == TimerPhase.PAUSED
        if paused != self._is_paused:
            self._is_paused = paused
            self._tray.setIcon(self._paused_icon if paused else self._active_icon)
            self._resume_action.setVisible(paused)

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.settings_requested.emit()
