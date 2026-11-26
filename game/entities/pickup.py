"""Health pickup: bobs gently and despawns after a lifetime if not collected."""
from __future__ import annotations

import math

from PySide6.QtCore import QRectF
from PySide6.QtGui import QBrush, QColor, QPen
from PySide6.QtWidgets import QGraphicsEllipseItem

from game.config import PICKUP_RADIUS, PICKUP_LIFETIME, COLOR_PICKUP


class Pickup(QGraphicsEllipseItem):
    def __init__(self, x: float, y: float) -> None:
        r = PICKUP_RADIUS
        super().__init__(QRectF(-r, -r, 2 * r, 2 * r))
        self.setBrush(QBrush(QColor(COLOR_PICKUP)))
        self.setPen(QPen(QColor("#ffffff"), 1.5))
        self.setPos(x, y)
        self.setZValue(3)
        self.radius = r
        self._base_y = y
        self._age = 0.0
        self.life_remaining = PICKUP_LIFETIME
        self.collected = False

    def update(self, dt: float) -> bool:
        """Returns False once the pickup should be removed from the world."""
        self._age += dt
        self.life_remaining -= dt
        self.setY(self._base_y + math.sin(self._age * 3.0) * 4.0)
        if self.life_remaining <= 1.5:
            # Flicker as a warning right before despawn.
            self.setVisible(int(self._age * 8) % 2 == 0)
        if self.life_remaining <= 0:
            return False
        return True
