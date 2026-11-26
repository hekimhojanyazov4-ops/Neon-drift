"""Tracks currently-pressed keys and mouse state for the gameplay view.

The QGraphicsView subclass forwards its key/mouse events here instead of
acting on them directly, keeping "what is the current input state" separate
from "what widget receives OS events".
"""
from __future__ import annotations

from PySide6.QtCore import QPointF, Qt


class InputSystem:
    def __init__(self) -> None:
        self._pressed_keys: set[int] = set()
        self._mouse_scene_pos = QPointF(0, 0)
        self._mouse_down = False

    # -- keyboard --------------------------------------------------------
    def key_pressed(self, key: int) -> None:
        self._pressed_keys.add(key)

    def key_released(self, key: int) -> None:
        self._pressed_keys.discard(key)

    def is_down(self, key: int) -> bool:
        return key in self._pressed_keys

    def clear_keys(self) -> None:
        self._pressed_keys.clear()

    # -- mouse --------------------------------------------------------
    def set_mouse_pos(self, pos: QPointF) -> None:
        self._mouse_scene_pos = pos

    @property
    def mouse_pos(self) -> QPointF:
        return self._mouse_scene_pos

    def set_mouse_down(self, down: bool) -> None:
        self._mouse_down = down

    @property
    def mouse_down(self) -> bool:
        return self._mouse_down

    # -- convenience --------------------------------------------------------
    def movement_vector(self) -> QPointF:
        """Returns a (not necessarily normalized) WASD/arrow movement vector."""
        dx = 0.0
        dy = 0.0
        if self.is_down(Qt.Key.Key_W) or self.is_down(Qt.Key.Key_Up):
            dy -= 1.0
        if self.is_down(Qt.Key.Key_S) or self.is_down(Qt.Key.Key_Down):
            dy += 1.0
        if self.is_down(Qt.Key.Key_A) or self.is_down(Qt.Key.Key_Left):
            dx -= 1.0
        if self.is_down(Qt.Key.Key_D) or self.is_down(Qt.Key.Key_Right):
            dx += 1.0
        return QPointF(dx, dy)
