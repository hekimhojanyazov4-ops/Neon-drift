"""HUD overlay: score, health bar, and survival timer drawn above the scene.

Implemented as a transparent QWidget placed on top of the QGraphicsView
(rather than QGraphicsTextItem in world-space) so it never moves/rotates with
the camera and stays crisp regardless of zoom.
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel

from game.config import COLOR_HUD_TEXT, WIN_TIME_SECONDS
from game.ui.widgets import HealthBar


class Hud(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 0)

        top_row = QHBoxLayout()
        self.score_label = QLabel("Score: 0")
        self.timer_label = QLabel("Time: 0:00")
        self.wave_label = QLabel("Wave difficulty rising...")
        for lbl in (self.score_label, self.timer_label, self.wave_label):
            lbl.setStyleSheet(f"color: {COLOR_HUD_TEXT}; font-size: 18px; font-weight: 600;")
        top_row.addWidget(self.score_label)
        top_row.addStretch(1)
        top_row.addWidget(self.wave_label)
        top_row.addStretch(1)
        top_row.addWidget(self.timer_label)
        root.addLayout(top_row)

        self.health_bar = HealthBar(self)
        self.health_bar.setFixedWidth(260)
        root.addWidget(self.health_bar, alignment=Qt.AlignmentFlag.AlignLeft)

        self.dash_label = QLabel("Dash: Ready")
        self.dash_label.setStyleSheet(f"color: {COLOR_HUD_TEXT}; font-size: 13px;")
        root.addWidget(self.dash_label, alignment=Qt.AlignmentFlag.AlignLeft)

        root.addStretch(1)

    def update_hud(self, score: int, health_fraction: float, elapsed_seconds: float, dash_ready: bool) -> None:
        self.score_label.setText(f"Score: {score}")
        minutes = int(elapsed_seconds) // 60
        seconds = int(elapsed_seconds) % 60
        remaining = max(0.0, WIN_TIME_SECONDS - elapsed_seconds)
        rem_minutes = int(remaining) // 60
        rem_seconds = int(remaining) % 60
        self.timer_label.setText(f"Time: {minutes}:{seconds:02d}  (Win in {rem_minutes}:{rem_seconds:02d})")
        self.health_bar.set_health_fraction(health_fraction)
        self.dash_label.setText("Dash: Ready" if dash_ready else "Dash: Cooling down")
