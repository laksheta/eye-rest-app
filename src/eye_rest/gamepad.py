"""Lightweight Windows XInput gamepad poller using Python's built-in ctypes."""

from __future__ import annotations

import ctypes
import sys
from collections.abc import Callable

from PySide6.QtCore import QObject, QTimer, Signal

# Standard XInput digital button bitmasks
XINPUT_GAMEPAD_DPAD_UP = 0x0001
XINPUT_GAMEPAD_DPAD_DOWN = 0x0002
XINPUT_GAMEPAD_DPAD_LEFT = 0x0004
XINPUT_GAMEPAD_DPAD_RIGHT = 0x0008
XINPUT_GAMEPAD_START = 0x0010
XINPUT_GAMEPAD_BACK = 0x0020
XINPUT_GAMEPAD_LEFT_THUMB = 0x0040
XINPUT_GAMEPAD_RIGHT_THUMB = 0x0080
XINPUT_GAMEPAD_LEFT_SHOULDER = 0x0100
XINPUT_GAMEPAD_RIGHT_SHOULDER = 0x0200
XINPUT_GAMEPAD_A = 0x1000
XINPUT_GAMEPAD_B = 0x2000
XINPUT_GAMEPAD_X = 0x4000
XINPUT_GAMEPAD_Y = 0x8000

XINPUT_GAMEPAD_SKIP_MASK = (
    XINPUT_GAMEPAD_A
    | XINPUT_GAMEPAD_B
    | XINPUT_GAMEPAD_X
    | XINPUT_GAMEPAD_Y
    | XINPUT_GAMEPAD_START
    | XINPUT_GAMEPAD_BACK
)

XINPUT_GAMEPAD_ALL_BUTTONS_MASK = 0xF3FF

MAX_CONTROLLERS = 4
ERROR_SUCCESS = 0
_XINPUT_DLL_CANDIDATES = ("xinput1_4.dll", "xinput1_3.dll", "xinput9_1_0.dll")


class _XInputGamepad(ctypes.Structure):
    _fields_ = [
        ("wButtons", ctypes.c_ushort),
        ("bLeftTrigger", ctypes.c_ubyte),
        ("bRightTrigger", ctypes.c_ubyte),
        ("sThumbLX", ctypes.c_short),
        ("sThumbLY", ctypes.c_short),
        ("sThumbRX", ctypes.c_short),
        ("sThumbRY", ctypes.c_short),
    ]


class _XInputState(ctypes.Structure):
    _fields_ = [
        ("dwPacketNumber", ctypes.c_ulong),
        ("Gamepad", _XInputGamepad),
    ]


def _load_xinput_get_state() -> Callable[[int], int | None] | None:
    """Return a callable returning wButtons for a controller slot, or None if unavailable."""
    if sys.platform != "win32":
        return None

    dll = None
    for name in _XINPUT_DLL_CANDIDATES:
        try:
            dll = ctypes.windll.LoadLibrary(name)
            break
        except OSError:
            continue

    if dll is None:
        return None

    xinput_get_state = dll.XInputGetState
    xinput_get_state.argtypes = [ctypes.c_ulong, ctypes.POINTER(_XInputState)]
    xinput_get_state.restype = ctypes.c_ulong

    def read_buttons(user_index: int) -> int | None:
        state = _XInputState()
        result = xinput_get_state(user_index, ctypes.byref(state))
        if result != ERROR_SUCCESS:
            return None
        return int(state.Gamepad.wButtons)

    return read_buttons


class ButtonEdgeDetector:
    """Detects fresh (rising-edge) button presses across connected controllers."""

    def __init__(self, max_controllers: int = MAX_CONTROLLERS) -> None:
        self._max_controllers = max_controllers
        self._previous: list[int] = [0] * max_controllers

    def reset(self, states: list[int | None]) -> None:
        """Seed previous button masks so already-held buttons do not trigger."""
        self._previous = [
            int(states[i]) if i < len(states) and states[i] is not None else 0
            for i in range(self._max_controllers)
        ]

    def update(self, states: list[int | None]) -> int:
        """Return bitmask of buttons newly pressed since the previous poll."""
        newly_pressed = 0
        for i in range(self._max_controllers):
            raw = states[i] if i < len(states) else None
            if raw is None:
                self._previous[i] = 0
                continue
            current = int(raw)
            newly_pressed |= current & ~self._previous[i]
            self._previous[i] = current
        return newly_pressed


class GamepadWatcher(QObject):
    """Polls connected XInput controllers only while a break overlay is active."""

    button_pressed = Signal(int)

    def __init__(
        self,
        parent: QObject | None = None,
        *,
        reader: Callable[[int], int | None] | None = None,
        max_controllers: int = MAX_CONTROLLERS,
    ) -> None:
        super().__init__(parent)
        self._reader = reader
        self._reader_loaded = reader is not None
        self._max_controllers = max_controllers
        self._detector = ButtonEdgeDetector(max_controllers)

        self._poll_timer = QTimer(self)
        self._poll_timer.timeout.connect(self._poll)

    def _ensure_reader(self) -> Callable[[int], int | None] | None:
        if not self._reader_loaded:
            self._reader = _load_xinput_get_state()
            self._reader_loaded = True
        return self._reader

    def _read_all(self) -> list[int | None]:
        reader = self._ensure_reader()
        if reader is None:
            return [None] * self._max_controllers
        return [reader(i) for i in range(self._max_controllers)]

    @property
    def is_running(self) -> bool:
        return self._poll_timer.isActive()

    def start(self, interval_ms: int = 100) -> None:
        """Begin polling XInput controllers, ignoring any buttons already held."""
        if self._ensure_reader() is None:
            return
        self._detector.reset(self._read_all())
        self._poll_timer.setInterval(interval_ms)
        self._poll_timer.start()

    def stop(self) -> None:
        """Stop polling so zero CPU is used outside breaks."""
        self._poll_timer.stop()

    def _poll(self) -> None:
        newly_pressed = self._detector.update(self._read_all())
        if newly_pressed:
            self.button_pressed.emit(newly_pressed)
