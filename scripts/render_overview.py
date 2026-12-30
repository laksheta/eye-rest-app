"""Reproducibly render visuals/overview.png from the real PySide6 UI widgets."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication

from eye_rest.config import AppConfig
from eye_rest.overlay import MonitorOverlay
from eye_rest.settings_dialog import SettingsDialog
from eye_rest.warning_pill import WarningPill


def _draw_card_frame(
    painter: QPainter, x: int, y: int, w: int, h: int, title: str
) -> None:
    painter.setPen(QColor("#94A3B8"))
    painter.setFont(QFont("Segoe UI", 11))
    painter.drawText(x, y - 10, title)

    painter.setPen(QPen(QColor("#243042"), 1))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRoundedRect(x - 1, y - 1, w + 2, h + 2, 6, 6)


def main() -> int:
    app = QApplication([])
    screen = QGuiApplication.primaryScreen()

    # Render real PySide6 widgets (without showing any window on screen)
    short_overlay = MonitorOverlay(screen, is_primary=True, is_long_break=False)
    short_overlay.setFixedSize(720, 275)
    short_overlay.update_countdown(20)
    short_pm = short_overlay.grab()

    long_overlay = MonitorOverlay(screen, is_primary=True, is_long_break=True)
    long_overlay.setFixedSize(720, 275)
    long_overlay.update_countdown(300)
    long_pm = long_overlay.grab()

    pill = WarningPill()
    pill.update_countdown(10, is_long_break=True)
    pill.adjustSize()
    pill_pm = pill.grab()

    dialog = SettingsDialog(AppConfig())
    dialog.adjustSize()
    dialog_pm = dialog.grab()

    # Compose onto a clean dark canvas
    margin = 36
    gap_x = 44
    gap_y = 48
    left_w = short_pm.width()
    right_w = max(pill_pm.width(), dialog_pm.width())

    canvas_w = margin * 2 + left_w + gap_x + right_w
    left_h = 26 + short_pm.height() + gap_y + 26 + long_pm.height()
    right_h = 26 + pill_pm.height() + gap_y + 26 + dialog_pm.height()
    canvas_h = margin * 2 + max(left_h, right_h)

    canvas = QPixmap(canvas_w, canvas_h)
    canvas.fill(QColor("#0B0E14"))

    painter = QPainter(canvas)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    # Left column: Short & Long Break overlays
    lx = margin
    ly1 = margin + 26
    _draw_card_frame(
        painter,
        lx,
        ly1,
        short_pm.width(),
        short_pm.height(),
        "Short Break Overlay — 20-20-20 (Esc / Skip to unlock)",
    )
    painter.drawPixmap(lx, ly1, short_pm)

    ly2 = ly1 + short_pm.height() + gap_y + 26
    _draw_card_frame(
        painter,
        lx,
        ly2,
        long_pm.width(),
        long_pm.height(),
        "Long Break Overlay — Hourly Reset (every 3 cycles)",
    )
    painter.drawPixmap(lx, ly2, long_pm)

    # Right column: Warning Pill + Settings Window
    rx = margin + left_w + gap_x
    ry1 = margin + 26
    painter.setPen(QColor("#94A3B8"))
    painter.setFont(QFont("Segoe UI", 11))
    painter.drawText(rx, ry1 - 10, "Pre-Break Warning Pill (corner)")
    painter.drawPixmap(rx, ry1, pill_pm)

    ry2 = ry1 + pill_pm.height() + gap_y + 26
    _draw_card_frame(
        painter,
        rx,
        ry2,
        dialog_pm.width(),
        dialog_pm.height(),
        "Settings Window",
    )
    painter.drawPixmap(rx, ry2, dialog_pm)

    painter.end()

    out_path = Path(__file__).resolve().parents[1] / "visuals" / "overview.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(str(out_path), "PNG")
    print(f"Saved {out_path} ({canvas_w}x{canvas_h})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
