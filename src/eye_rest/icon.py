"""Programmatically rendered minimal system tray and window icons."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap


def create_app_icon(*, paused: bool = False, size: int = 64) -> QIcon:
    """Render a crisp minimal eye-rest icon for the system tray and dialogs."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    margin = size * 0.08
    outer_rect = QRectF(margin, margin, size - 2 * margin, size - 2 * margin)

    # Calm dark circle background
    bg_color = QColor("#252B36") if paused else QColor("#141923")
    border_color = QColor("#64748B") if paused else QColor("#4FD1C5")
    painter.setBrush(bg_color)
    painter.setPen(QPen(border_color, size * 0.07))
    painter.drawEllipse(outer_rect)

    if paused:
        # Subtle pause bars
        bar_w = size * 0.11
        bar_h = size * 0.34
        top = (size - bar_h) / 2
        left_x = size * 0.33
        right_x = size * 0.56
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#CBD5E1"))
        painter.drawRoundedRect(QRectF(left_x, top, bar_w, bar_h), bar_w * 0.35, bar_w * 0.35)
        painter.drawRoundedRect(QRectF(right_x, top, bar_w, bar_h), bar_w * 0.35, bar_w * 0.35)
    else:
        # Minimal calm eye silhouette
        eye_path = QPainterPath()
        left = QPointF(size * 0.22, size * 0.50)
        right = QPointF(size * 0.78, size * 0.50)
        eye_path.moveTo(left)
        eye_path.quadTo(QPointF(size * 0.50, size * 0.26), right)
        eye_path.quadTo(QPointF(size * 0.50, size * 0.74), left)

        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#E2E8F0"), size * 0.065, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawPath(eye_path)

        # Soft teal pupil
        pupil_r = size * 0.105
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#4FD1C5"))
        painter.drawEllipse(QPointF(size * 0.50, size * 0.50), pupil_r, pupil_r)

    painter.end()
    return QIcon(pixmap)
