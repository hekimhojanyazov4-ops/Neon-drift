"""Small reusable styled widgets shared across menu/settings/HUD scenes."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QPushButton, QProgressBar

from game.config import COLOR_HEALTH_OK, COLOR_HEALTH_LOW


class NeonButton(QPushButton):
    """A QPushButton with a neon-outline style consistent with the art style."""

    def __init__(self, text: str, parent=None) -> None:
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(44)
        self.setStyleSheet(
            """
            QPushButton {
                background-color: rgba(20, 28, 48, 220);
                color: #eafcff;
                border: 2px solid #39f2ff;
                border-radius: 10px;
                font-size: 16px;
                font-weight: 600;
                padding: 6px 18px;
            }
            QPushButton:hover {
                background-color: rgba(57, 242, 255, 40);
                border-color: #aafbff;
            }
            QPushButton:pressed {
                background-color: rgba(57, 242, 255, 90);
            }
            QPushButton:disabled {
                color: #6a7a8a;
                border-color: #3a4a5a;
            }
            """
        )


class HealthBar(QProgressBar):
    """A styled progress bar that turns red as health drops low."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setTextVisible(False)
        self.setRange(0, 100)
        self.setFixedHeight(18)
        self._apply_style(COLOR_HEALTH_OK)

    def _apply_style(self, chunk_color: str) -> None:
        self.setStyleSheet(
            f"""
            QProgressBar {{
                background-color: rgba(10, 14, 26, 200);
                border: 2px solid #39f2ff;
                border-radius: 8px;
            }}
            QProgressBar::chunk {{
                background-color: {chunk_color};
                border-radius: 6px;
            }}
            """
        )

    def set_health_fraction(self, fraction: float) -> None:
        fraction = max(0.0, min(1.0, fraction))
        self.setValue(int(fraction * 100))
        self._apply_style(COLOR_HEALTH_OK if fraction > 0.3 else COLOR_HEALTH_LOW)
