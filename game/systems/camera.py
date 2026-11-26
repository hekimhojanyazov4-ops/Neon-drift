"""Smooth camera follow + screen shake on top of QGraphicsView.centerOn."""
from __future__ import annotations

import random

from PySide6.QtCore import QPointF
from PySide6.QtWidgets import QGraphicsView

from game.config import CAMERA_LERP, SHAKE_DECAY


class Camera:
    def __init__(self, view: QGraphicsView) -> None:
        self._view = view
        self._current = QPointF(0, 0)
        self._shake_strength = 0.0

    def snap_to(self, target: QPointF) -> None:
        self._current = QPointF(target)
        self._view.centerOn(self._current)

    def shake(self, strength: float) -> None:
        self._shake_strength = max(self._shake_strength, strength)

    def update(self, target: QPointF, dt: float) -> None:
        # Exponential smoothing toward the target position.
        t = min(1.0, CAMERA_LERP * dt)
        self._current = QPointF(
            self._current.x() + (target.x() - self._current.x()) * t,
            self._current.y() + (target.y() - self._current.y()) * t,
        )

        render_pos = QPointF(self._current)
        if self._shake_strength > 0.01:
            offset_x = random.uniform(-1, 1) * self._shake_strength
            offset_y = random.uniform(-1, 1) * self._shake_strength
            render_pos += QPointF(offset_x, offset_y)
            self._shake_strength = max(0.0, self._shake_strength - SHAKE_DECAY * dt)

        self._view.centerOn(render_pos)
