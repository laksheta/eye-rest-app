"""Main application controller wiring timer state to the PySide6 UI."""

from __future__ import annotations

import sys

from PySide6.QtCore import QObject, QTimer
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication, QDialog, QSystemTrayIcon

from eye_rest.autostart import set_start_with_windows
from eye_rest.config import AppConfig, load_config, save_config
from eye_rest.gamepad import GamepadWatcher
from eye_rest.icon import create_app_icon
from eye_rest.overlay import MultiMonitorOverlayManager
from eye_rest.settings_dialog import SettingsDialog
from eye_rest.sound import play_end_chime
from eye_rest.timer import EyeRestTimer, TimerEvent, TimerPhase
from eye_rest.tray import TrayController
from eye_rest.warning_pill import WarningPill

INSTANCE_SERVER_NAME = "EyeRestAppSingleInstance"


def _acquire_single_instance_server(parent: QObject | None = None) -> QLocalServer | None:
    """Prevent duplicate background instances using a local IPC socket."""
    probe = QLocalSocket()
    probe.connectToServer(INSTANCE_SERVER_NAME)
    if probe.waitForConnected(150):
        probe.disconnectFromServer()
        return None

    QLocalServer.removeServer(INSTANCE_SERVER_NAME)
    server = QLocalServer(parent)
    if not server.listen(INSTANCE_SERVER_NAME):
        return None
    return server


class EyeRestApp(QObject):
    """Coordinates timer ticks, system tray, pre-break pill, overlays, and chime."""

    def __init__(self, qt_app: QApplication) -> None:
        super().__init__(qt_app)
        self._qt_app = qt_app
        self._config: AppConfig = load_config()
        self._timer = EyeRestTimer(self._config)

        self._tray = TrayController(self)
        self._pill = WarningPill()
        self._overlays = MultiMonitorOverlayManager(self)
        self._gamepad = GamepadWatcher(self)
        self._settings_dialog: SettingsDialog | None = None

        self._tray.pause_requested.connect(self._on_pause)
        self._tray.resume_requested.connect(self._on_resume)
        self._tray.take_break_requested.connect(self._on_take_break)
        self._tray.settings_requested.connect(self._on_open_settings)
        self._tray.quit_requested.connect(self._on_quit)

        self._pill.snooze_requested.connect(self._on_snooze)
        self._pill.pause_requested.connect(lambda: self._on_pause(None))

        self._overlays.skip_requested.connect(self._on_skip_break)
        self._overlays.dismiss_requested.connect(self._on_dismiss_break)
        self._gamepad.button_pressed.connect(self._overlays.handle_gamepad_buttons)

        self._tick_timer = QTimer(self)
        self._tick_timer.setInterval(1000)
        self._tick_timer.timeout.connect(self._on_tick)

    def start(self) -> None:
        self._tray.update_status(self._timer.phase, self._timer.status_text())
        self._tray.show()
        self._tick_timer.start()

    def _on_tick(self) -> None:
        events = self._timer.tick(1)
        self._handle_events(events)
        self._sync_ui()

    def _on_snooze(self) -> None:
        events = self._timer.snooze(5)
        self._handle_events(events)
        self._sync_ui()

    def _on_pause(self, minutes: int | None) -> None:
        events = self._timer.pause(minutes)
        self._handle_events(events)
        self._sync_ui()

    def _on_resume(self) -> None:
        events = self._timer.resume()
        self._handle_events(events)
        self._sync_ui()

    def _on_take_break(self) -> None:
        events = self._timer.take_break_now()
        self._handle_events(events)
        self._sync_ui()

    def _on_skip_break(self) -> None:
        events = self._timer.skip_break()
        self._handle_events(events)
        self._sync_ui()

    def _on_dismiss_break(self) -> None:
        events = self._timer.dismiss_break()
        self._handle_events(events)
        self._sync_ui()

    def _on_open_settings(self) -> None:
        if self._settings_dialog is not None:
            self._settings_dialog.raise_()
            self._settings_dialog.activateWindow()
            return

        dialog = SettingsDialog(self._config)
        self._settings_dialog = dialog
        result = dialog.exec()
        self._settings_dialog = None

        if result == QDialog.DialogCode.Accepted:
            new_config = dialog.build_config()
            self._config = new_config
            save_config(new_config)
            try:
                set_start_with_windows(new_config.start_with_windows)
            except OSError:
                pass
            self._timer.apply_config(new_config)
            self._sync_ui()

    def _handle_events(self, events: list[TimerEvent]) -> None:
        for event in events:
            if event == TimerEvent.ENTERED_WARNING:
                self._pill.show_warning(
                    self._timer.remaining_seconds,
                    is_long_break=self._timer.is_long_break,
                )
            elif event == TimerEvent.ENTERED_BREAK:
                self._pill.hide_warning()
                self._overlays.show_break(
                    self._timer.remaining_seconds,
                    is_long_break=self._timer.is_long_break,
                )
                self._gamepad.start()
            elif event == TimerEvent.BREAK_COMPLETED:
                play_end_chime(self._config.sound_enabled)
                self._overlays.show_break_complete()
            elif event in (TimerEvent.BREAK_DISMISSED, TimerEvent.BREAK_SKIPPED):
                self._gamepad.stop()
                self._overlays.hide_break()
            elif event in (TimerEvent.PAUSED, TimerEvent.SNOOZED):
                self._gamepad.stop()
                self._pill.hide_warning()
                self._overlays.hide_break()

    def _sync_ui(self) -> None:
        self._tray.update_status(self._timer.phase, self._timer.status_text())
        if self._timer.phase == TimerPhase.WARNING:
            if self._pill.isVisible():
                self._pill.update_countdown(
                    self._timer.remaining_seconds,
                    is_long_break=self._timer.is_long_break,
                )
            else:
                self._pill.show_warning(
                    self._timer.remaining_seconds,
                    is_long_break=self._timer.is_long_break,
                )
        else:
            self._pill.hide_warning()

        if self._timer.phase == TimerPhase.BREAK:
            self._overlays.update_countdown(self._timer.remaining_seconds)

    def _on_quit(self) -> None:
        self._tick_timer.stop()
        self._gamepad.stop()
        self._pill.hide_warning()
        self._overlays.hide_break(immediate=True)
        self._tray.hide()
        self._qt_app.quit()


def main() -> int:
    qt_app = QApplication(sys.argv)
    qt_app.setApplicationName("Eye Rest App")
    qt_app.setQuitOnLastWindowClosed(False)
    qt_app.setWindowIcon(create_app_icon())

    if not QSystemTrayIcon.isSystemTrayAvailable():
        return 1

    server = _acquire_single_instance_server(qt_app)
    if server is None:
        return 0

    controller = EyeRestApp(qt_app)
    controller.start()
    return qt_app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
