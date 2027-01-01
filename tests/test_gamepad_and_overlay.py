"""Unit tests for XInput gamepad edge detection and overlay input handling."""

from __future__ import annotations

import os

import pytest
from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QKeyEvent, QMouseEvent
from PySide6.QtWidgets import QApplication

from eye_rest.gamepad import (
    XINPUT_GAMEPAD_A,
    XINPUT_GAMEPAD_B,
    XINPUT_GAMEPAD_DPAD_UP,
    XINPUT_GAMEPAD_START,
    ButtonEdgeDetector,
    GamepadWatcher,
)
from eye_rest.overlay import MonitorOverlay, MultiMonitorOverlayManager


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def _key_event(key: Qt.Key, *, auto_repeat: bool = False) -> QKeyEvent:
    return QKeyEvent(
        QEvent.Type.KeyPress,
        key,
        Qt.KeyboardModifier.NoModifier,
        "",
        auto_repeat,
    )


def _mouse_press() -> QMouseEvent:
    return QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(10, 10),
        QPointF(10, 10),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )


def test_button_edge_detector_ignores_held_button_on_reset() -> None:
    detector = ButtonEdgeDetector(max_controllers=2)
    detector.reset([XINPUT_GAMEPAD_A, None])

    # Still held -> no new press
    assert detector.update([XINPUT_GAMEPAD_A, None]) == 0

    # Release -> still no new press
    assert detector.update([0, None]) == 0

    # Fresh press -> detected once
    assert detector.update([XINPUT_GAMEPAD_A, None]) == XINPUT_GAMEPAD_A
    assert detector.update([XINPUT_GAMEPAD_A, None]) == 0


def test_button_edge_detector_handles_disconnect_and_reconnect() -> None:
    detector = ButtonEdgeDetector(max_controllers=2)
    detector.reset([0, XINPUT_GAMEPAD_B])

    # Slot 1 disconnects
    assert detector.update([0, None]) == 0

    # Slot 1 reconnects with B pressed -> treated as rising edge
    assert detector.update([0, XINPUT_GAMEPAD_B]) == XINPUT_GAMEPAD_B


def test_gamepad_watcher_emits_on_fresh_press_only(qapp: QApplication) -> None:
    _ = qapp
    state = [XINPUT_GAMEPAD_A, None, None, None]
    watcher = GamepadWatcher(reader=lambda idx: state[idx])
    seen: list[int] = []
    watcher.button_pressed.connect(seen.append)

    watcher.start(interval_ms=1000)
    assert watcher.is_running

    # Held button at start must not trigger
    watcher._poll()
    assert seen == []

    # Release then press B triggers once
    state[0] = 0
    watcher._poll()
    state[0] = XINPUT_GAMEPAD_B
    watcher._poll()
    watcher._poll()
    assert seen == [XINPUT_GAMEPAD_B]

    watcher.stop()
    assert not watcher.is_running


def test_overlay_grace_period_and_key_handling(qapp: QApplication) -> None:
    now = 10.0
    screen = qapp.primaryScreen()
    assert screen is not None
    overlay = MonitorOverlay(
        screen,
        is_primary=True,
        grace_period_seconds=1.0,
        clock=lambda: now,
    )
    skipped: list[bool] = []
    dismissed: list[bool] = []
    overlay.skip_requested.connect(lambda: skipped.append(True))
    overlay.dismiss_requested.connect(lambda: dismissed.append(True))
    overlay.mark_shown()

    # Inside grace period: Esc is ignored
    overlay.keyPressEvent(_key_event(Qt.Key.Key_Escape))
    assert skipped == []

    # After grace period: non-Esc does not skip, Esc skips
    now = 11.1
    overlay.keyPressEvent(_key_event(Qt.Key.Key_A))
    overlay.keyPressEvent(_key_event(Qt.Key.Key_Space))
    assert skipped == []

    overlay.keyPressEvent(_key_event(Qt.Key.Key_Escape, auto_repeat=True))
    assert skipped == []

    overlay.keyPressEvent(_key_event(Qt.Key.Key_Escape))
    assert skipped == [True]

    # When complete: modifier ignored, any regular key or click dismisses
    overlay.show_complete()
    overlay.keyPressEvent(_key_event(Qt.Key.Key_Shift))
    overlay.keyPressEvent(_key_event(Qt.Key.Key_Control))
    assert dismissed == []

    overlay.keyPressEvent(_key_event(Qt.Key.Key_K))
    assert dismissed == [True]

    overlay.mousePressEvent(_mouse_press())
    assert dismissed == [True, True]

    overlay.close()


def test_overlay_secondary_monitor_shares_key_and_click_exit(qapp: QApplication) -> None:
    now = 0.0
    screen = qapp.primaryScreen()
    assert screen is not None
    overlay = MonitorOverlay(
        screen,
        is_primary=False,
        grace_period_seconds=1.0,
        clock=lambda: now,
    )
    skipped: list[bool] = []
    dismissed: list[bool] = []
    overlay.skip_requested.connect(lambda: skipped.append(True))
    overlay.dismiss_requested.connect(lambda: dismissed.append(True))
    overlay.mark_shown()

    now = 2.0
    overlay.keyPressEvent(_key_event(Qt.Key.Key_Escape))
    assert skipped == [True]

    overlay.show_complete()
    overlay.mousePressEvent(_mouse_press())
    assert dismissed == [True]

    overlay.close()


def test_overlay_manager_gamepad_buttons(qapp: QApplication) -> None:
    now = 5.0
    manager = MultiMonitorOverlayManager(grace_period_seconds=1.0, clock=lambda: now)
    skipped: list[bool] = []
    dismissed: list[bool] = []
    manager.skip_requested.connect(lambda: skipped.append(True))
    manager.dismiss_requested.connect(lambda: dismissed.append(True))

    # Inactive manager ignores gamepad buttons
    assert manager.handle_gamepad_buttons(XINPUT_GAMEPAD_START) is False

    manager.show_break(20)

    # Inside grace period -> ignored
    assert manager.handle_gamepad_buttons(XINPUT_GAMEPAD_A) is False
    assert skipped == []

    # After grace period -> D-pad does not skip, Start/face buttons skip
    now = 6.2
    assert manager.handle_gamepad_buttons(XINPUT_GAMEPAD_DPAD_UP) is False
    assert skipped == []

    assert manager.handle_gamepad_buttons(XINPUT_GAMEPAD_B) is True
    assert skipped == [True]

    # When complete -> any button (including D-pad) dismisses
    manager.show_break_complete()
    assert manager.handle_gamepad_buttons(XINPUT_GAMEPAD_DPAD_UP) is True
    assert dismissed == [True]

    manager.hide_break(immediate=True)
