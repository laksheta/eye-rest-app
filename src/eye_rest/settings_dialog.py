"""Minimal Settings dialog for Eye Rest App."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from eye_rest.config import (
    MAX_BREAK_SECONDS,
    MAX_LONG_BREAK_EVERY,
    MAX_LONG_BREAK_MINUTES,
    MAX_WARNING_SECONDS,
    MAX_WORK_MINUTES,
    MIN_BREAK_SECONDS,
    MIN_LONG_BREAK_EVERY,
    MIN_LONG_BREAK_MINUTES,
    MIN_WARNING_SECONDS,
    MIN_WORK_MINUTES,
    AppConfig,
)
from eye_rest.icon import create_app_icon


class SettingsDialog(QDialog):
    """Clean, distraction-free settings window."""

    def __init__(self, config: AppConfig, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Eye Rest — Settings")
        self.setWindowIcon(create_app_icon())
        self.setFixedWidth(340)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)

        self.setStyleSheet(
            """
            QDialog {
                background-color: #141820;
                color: #E6EAF0;
                font-family: "Segoe UI", sans-serif;
                font-size: 13px;
            }
            QLabel {
                color: #CBD5E1;
            }
            QSpinBox {
                background-color: #1E2430;
                color: #F1F5F9;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 4px 8px;
                min-width: 96px;
            }
            QSpinBox:focus {
                border-color: #4FD1C5;
            }
            QSpinBox:disabled {
                color: #64748B;
                background-color: #161B24;
                border-color: #1E293B;
            }
            QCheckBox {
                color: #CBD5E1;
                spacing: 8px;
                padding-top: 4px;
            }
            QPushButton {
                background-color: #1E2430;
                color: #E2E8F0;
                border: 1px solid #334155;
                border-radius: 7px;
                padding: 6px 16px;
            }
            QPushButton:hover {
                background-color: #283141;
            }
            QPushButton#saveButton {
                background-color: #2A9D8F;
                border-color: #2A9D8F;
                color: #0B1215;
                font-weight: 600;
            }
            QPushButton#saveButton:hover {
                background-color: #36B5A5;
            }
            """
        )

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 20, 22, 18)
        root.setSpacing(14)

        title = QLabel("Schedule & Behavior", self)
        title.setStyleSheet("color: #F8FAFC; font-size: 15px; font-weight: 600;")
        root.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self._work_spin = QSpinBox(self)
        self._work_spin.setRange(MIN_WORK_MINUTES, MAX_WORK_MINUTES)
        self._work_spin.setSuffix(" min")
        self._work_spin.setValue(config.work_minutes)
        form.addRow("Work interval", self._work_spin)

        self._break_spin = QSpinBox(self)
        self._break_spin.setRange(MIN_BREAK_SECONDS, MAX_BREAK_SECONDS)
        self._break_spin.setSuffix(" sec")
        self._break_spin.setValue(config.break_seconds)
        form.addRow("Break duration", self._break_spin)

        self._warning_spin = QSpinBox(self)
        self._warning_spin.setRange(MIN_WARNING_SECONDS, MAX_WARNING_SECONDS)
        self._warning_spin.setSuffix(" sec")
        self._warning_spin.setSpecialValueText("Off")
        self._warning_spin.setValue(config.warning_seconds)
        form.addRow("Pre-break warning", self._warning_spin)

        root.addLayout(form)

        self._long_break_check = QCheckBox("Enable long breaks", self)
        self._long_break_check.setChecked(config.long_break_enabled)
        root.addWidget(self._long_break_check)

        long_form = QFormLayout()
        long_form.setSpacing(10)
        long_form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self._long_every_spin = QSpinBox(self)
        self._long_every_spin.setRange(MIN_LONG_BREAK_EVERY, MAX_LONG_BREAK_EVERY)
        self._long_every_spin.setSuffix(" cycles")
        self._long_every_spin.setValue(config.long_break_every)
        long_form.addRow("Long break every", self._long_every_spin)

        self._long_minutes_spin = QSpinBox(self)
        self._long_minutes_spin.setRange(MIN_LONG_BREAK_MINUTES, MAX_LONG_BREAK_MINUTES)
        self._long_minutes_spin.setSuffix(" min")
        self._long_minutes_spin.setValue(config.long_break_minutes)
        long_form.addRow("Long break duration", self._long_minutes_spin)

        root.addLayout(long_form)

        self._long_break_check.toggled.connect(self._sync_long_break_fields)
        self._sync_long_break_fields(config.long_break_enabled)

        self._sound_check = QCheckBox("Play soft chime when break ends", self)
        self._sound_check.setChecked(config.sound_enabled)
        root.addWidget(self._sound_check)

        self._startup_check = QCheckBox("Start with Windows", self)
        self._startup_check.setChecked(config.start_with_windows)
        root.addWidget(self._startup_check)

        buttons = QHBoxLayout()
        buttons.setSpacing(8)
        buttons.addStretch(1)

        cancel_btn = QPushButton("Cancel", self)
        cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(cancel_btn)

        save_btn = QPushButton("Save", self)
        save_btn.setObjectName("saveButton")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self.accept)
        buttons.addWidget(save_btn)

        root.addSpacing(4)
        root.addLayout(buttons)

    def _sync_long_break_fields(self, enabled: bool) -> None:
        self._long_every_spin.setEnabled(enabled)
        self._long_minutes_spin.setEnabled(enabled)

    def build_config(self) -> AppConfig:
        return AppConfig(
            work_minutes=self._work_spin.value(),
            break_seconds=self._break_spin.value(),
            warning_seconds=self._warning_spin.value(),
            long_break_enabled=self._long_break_check.isChecked(),
            long_break_every=self._long_every_spin.value(),
            long_break_minutes=self._long_minutes_spin.value(),
            sound_enabled=self._sound_check.isChecked(),
            start_with_windows=self._startup_check.isChecked(),
        ).normalized()
