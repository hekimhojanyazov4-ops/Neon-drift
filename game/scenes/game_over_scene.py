"""Shown after death (Game Over) or after surviving the win duration (Victory)."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel

from game.config import COLOR_BG, COLOR_HUD_TEXT, COLOR_ENEMY, COLOR_PICKUP
from game.ui.widgets import NeonButton


class GameOverScene(QWidget):
    restart_requested = Signal()
    menu_requested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setStyleSheet(f"background-color: {COLOR_BG};")

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(16)

        self.title_label = QLabel("GAME OVER")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet(f"color: {COLOR_ENEMY}; font-size: 40px; font-weight: 800;")
        layout.addWidget(self.title_label)

        self.score_label = QLabel("Score: 0")
        self.score_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.score_label.setStyleSheet(f"color: {COLOR_HUD_TEXT}; font-size: 20px;")
        layout.addWidget(self.score_label)

        self.high_score_label = QLabel("High Score: 0")
        self.high_score_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.high_score_label.setStyleSheet(f"color: {COLOR_HUD_TEXT}; font-size: 16px; margin-bottom: 16px;")
        layout.addWidget(self.high_score_label)

        restart_btn = NeonButton("Play Again")
        restart_btn.setFixedWidth(220)
        restart_btn.clicked.connect(self.restart_requested.emit)
        layout.addWidget(restart_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        menu_btn = NeonButton("Main Menu")
        menu_btn.setFixedWidth(220)
        menu_btn.clicked.connect(self.menu_requested.emit)
        layout.addWidget(menu_btn, alignment=Qt.AlignmentFlag.AlignCenter)

    def show_result(self, won: bool, score: int, high_score: int) -> None:
        if won:
            self.title_label.setText("VICTORY!")
            self.title_label.setStyleSheet(f"color: {COLOR_PICKUP}; font-size: 40px; font-weight: 800;")
        else:
            self.title_label.setText("GAME OVER")
            self.title_label.setStyleSheet(f"color: {COLOR_ENEMY}; font-size: 40px; font-weight: 800;")
        self.score_label.setText(f"Score: {score}")
        self.high_score_label.setText(f"High Score: {high_score}")
