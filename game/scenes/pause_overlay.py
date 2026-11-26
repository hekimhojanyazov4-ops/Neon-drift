"""Semi-transparent pause overlay drawn above the frozen gameplay view."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel

from game.config import COLOR_PLAYER, COLOR_HUD_TEXT
from game.ui.widgets import NeonButton


class PauseOverlay(QWidget):
    resume_requested = Signal()
    restart_requested = Signal()
    menu_requested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setStyleSheet("background-color: rgba(5, 8, 16, 200);")

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(16)

        title = QLabel("PAUSED")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"color: {COLOR_PLAYER}; font-size: 36px; font-weight: 800;")
        layout.addWidget(title)

        hint = QLabel("Esc to resume")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setStyleSheet(f"color: {COLOR_HUD_TEXT}; font-size: 13px;")
        layout.addWidget(hint)

        resume_btn = NeonButton("Resume")
        resume_btn.setFixedWidth(220)
        resume_btn.clicked.connect(self.resume_requested.emit)
        layout.addWidget(resume_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        restart_btn = NeonButton("Restart")
        restart_btn.setFixedWidth(220)
        restart_btn.clicked.connect(self.restart_requested.emit)
        layout.addWidget(restart_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        menu_btn = NeonButton("Main Menu")
        menu_btn.setFixedWidth(220)
        menu_btn.clicked.connect(self.menu_requested.emit)
        layout.addWidget(menu_btn, alignment=Qt.AlignmentFlag.AlignCenter)
