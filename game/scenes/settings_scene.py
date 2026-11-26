"""Settings: master volume slider + mute checkbox, persisted via SaveSystem."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSlider, QCheckBox

from game.config import COLOR_BG, COLOR_HUD_TEXT, COLOR_PLAYER
from game.systems.save_system import SaveSystem
from game.systems.audio_system import AudioSystem
from game.ui.widgets import NeonButton


class SettingsScene(QWidget):
    back_requested = Signal()

    def __init__(self, save_system: SaveSystem, audio_system: AudioSystem, parent=None) -> None:
        super().__init__(parent)
        self._save_system = save_system
        self._audio_system = audio_system
        self.setStyleSheet(f"background-color: {COLOR_BG};")

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(22)

        title = QLabel("SETTINGS")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"color: {COLOR_PLAYER}; font-size: 32px; font-weight: 800;")
        layout.addWidget(title)

        vol_row = QHBoxLayout()
        vol_label = QLabel("Master Volume")
        vol_label.setStyleSheet(f"color: {COLOR_HUD_TEXT}; font-size: 16px;")
        self.vol_slider = QSlider(Qt.Orientation.Horizontal)
        self.vol_slider.setRange(0, 100)
        self.vol_slider.setFixedWidth(260)
        self.vol_slider.valueChanged.connect(self._on_volume_changed)
        vol_row.addWidget(vol_label)
        vol_row.addWidget(self.vol_slider)
        layout.addLayout(vol_row)

        self.mute_checkbox = QCheckBox("Mute all audio")
        self.mute_checkbox.setStyleSheet(f"color: {COLOR_HUD_TEXT}; font-size: 15px;")
        self.mute_checkbox.toggled.connect(self._on_mute_toggled)
        layout.addWidget(self.mute_checkbox, alignment=Qt.AlignmentFlag.AlignCenter)

        back_btn = NeonButton("Back")
        back_btn.setFixedWidth(200)
        back_btn.clicked.connect(self.back_requested.emit)
        layout.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def load_from_save(self) -> None:
        data = self._save_system.load()
        self.vol_slider.blockSignals(True)
        self.vol_slider.setValue(int(data.settings.master_volume * 100))
        self.vol_slider.blockSignals(False)
        self.mute_checkbox.blockSignals(True)
        self.mute_checkbox.setChecked(data.settings.muted)
        self.mute_checkbox.blockSignals(False)
        self._audio_system.set_master_volume(data.settings.master_volume)
        self._audio_system.set_muted(data.settings.muted)

    def _on_volume_changed(self, value: int) -> None:
        volume = value / 100.0
        self._audio_system.set_master_volume(volume)
        data = self._save_system.load()
        data.settings.master_volume = volume
        self._save_system.save(data)

    def _on_mute_toggled(self, checked: bool) -> None:
        self._audio_system.set_muted(checked)
        data = self._save_system.load()
        data.settings.muted = checked
        self._save_system.save(data)
