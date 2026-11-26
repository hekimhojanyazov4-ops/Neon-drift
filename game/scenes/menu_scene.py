"""Main menu: Play / Settings / Quit."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel

from game.config import COLOR_BG, COLOR_PLAYER, COLOR_HUD_TEXT
from game.systems.save_system import SaveSystem
from game.ui.widgets import NeonButton


class MenuScene(QWidget):
    play_requested = Signal()
    settings_requested = Signal()
    quit_requested = Signal()

    def __init__(self, save_system: SaveSystem, parent=None) -> None:
        super().__init__(parent)
        self._save_system = save_system
        self.setStyleSheet(f"background-color: {COLOR_BG};")

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(18)

        title = QLabel("NEON DRIFT ARENA")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(
            f"color: {COLOR_PLAYER}; font-size: 48px; font-weight: 800; letter-spacing: 4px;"
        )
        layout.addWidget(title)

        subtitle = QLabel("Survive the swarm. WASD move - Mouse aim - Click shoot - Space dash")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet(f"color: {COLOR_HUD_TEXT}; font-size: 14px;")
        layout.addWidget(subtitle)

        self.high_score_label = QLabel()
        self.high_score_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.high_score_label.setStyleSheet(f"color: {COLOR_HUD_TEXT}; font-size: 16px; margin-bottom: 20px;")
        layout.addWidget(self.high_score_label)

        play_btn = NeonButton("Play")
        play_btn.setFixedWidth(220)
        play_btn.clicked.connect(self.play_requested.emit)
        layout.addWidget(play_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        settings_btn = NeonButton("Settings")
        settings_btn.setFixedWidth(220)
        settings_btn.clicked.connect(self.settings_requested.emit)
        layout.addWidget(settings_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        quit_btn = NeonButton("Quit")
        quit_btn.setFixedWidth(220)
        quit_btn.clicked.connect(self.quit_requested.emit)
        layout.addWidget(quit_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def refresh(self) -> None:
        data = self._save_system.load()
        self.high_score_label.setText(f"High Score: {data.high_score}")
