"""Player entity: WASD movement, mouse aim, dash, health with i-frames."""
from __future__ import annotations

import math

from PySide6.QtCore import QRectF
from PySide6.QtGui import QBrush, QColor, QPen
from PySide6.QtWidgets import QGraphicsEllipseItem

from game.config import (
    PLAYER_RADIUS,
    PLAYER_SPEED,
    PLAYER_MAX_HEALTH,
    PLAYER_INVULN_ON_HIT,
    DASH_SPEED_MULT,
    DASH_DURATION,
    DASH_COOLDOWN,
    ARENA_MARGIN,
    WORLD_W,
    WORLD_H,
    COLOR_PLAYER,
    COLOR_PLAYER_OUTLINE,
)


class Player(QGraphicsEllipseItem):
    def __init__(self, x: float, y: float) -> None:
        r = PLAYER_RADIUS
        super().__init__(QRectF(-r, -r, 2 * r, 2 * r))
        self.setBrush(QBrush(QColor(COLOR_PLAYER)))
        self.setPen(QPen(QColor(COLOR_PLAYER_OUTLINE), 2))
        self.setPos(x, y)
        self.setZValue(10)

        self.radius = r
        self.max_health = PLAYER_MAX_HEALTH
        self.health = PLAYER_MAX_HEALTH
        self.aim_angle = 0.0

        self._invuln_remaining = 0.0
        self._dash_time_remaining = 0.0
        self._dash_cooldown_remaining = 0.0
        self._dash_dir = (0.0, 0.0)

    @property
    def is_invulnerable(self) -> bool:
        return self._invuln_remaining > 0 or self._dash_time_remaining > 0

    @property
    def can_dash(self) -> bool:
        return self._dash_cooldown_remaining <= 0 and self._dash_time_remaining <= 0

    def start_dash(self, dir_x: float, dir_y: float) -> None:
        if not self.can_dash:
            return
        length = math.hypot(dir_x, dir_y)
        if length < 1e-3:
            # Dash in facing direction if not currently moving.
            dir_x, dir_y = math.cos(self.aim_angle), math.sin(self.aim_angle)
            length = 1.0
        self._dash_dir = (dir_x / length, dir_y / length)
        self._dash_time_remaining = DASH_DURATION
        self._dash_cooldown_remaining = DASH_COOLDOWN

    def set_aim_toward(self, target_x: float, target_y: float) -> None:
        dx = target_x - self.x()
        dy = target_y - self.y()
        if abs(dx) > 1e-3 or abs(dy) > 1e-3:
            self.aim_angle = math.atan2(dy, dx)
            self.setRotation(math.degrees(self.aim_angle))

    def take_damage(self, amount: float) -> bool:
        """Returns True if the player died from this hit."""
        if self.is_invulnerable:
            return False
        self.health -= amount
        self._invuln_remaining = PLAYER_INVULN_ON_HIT
        return self.health <= 0

    def heal(self, amount: float) -> None:
        self.health = min(self.max_health, self.health + amount)

    def update(self, dt: float, move_dir_x: float, move_dir_y: float) -> None:
        if self._invuln_remaining > 0:
            self._invuln_remaining -= dt
        if self._dash_cooldown_remaining > 0:
            self._dash_cooldown_remaining -= dt

        if self._dash_time_remaining > 0:
            self._dash_time_remaining -= dt
            speed = PLAYER_SPEED * DASH_SPEED_MULT
            dx, dy = self._dash_dir
        else:
            length = math.hypot(move_dir_x, move_dir_y)
            if length > 1e-3:
                dx, dy = move_dir_x / length, move_dir_y / length
            else:
                dx, dy = 0.0, 0.0
            speed = PLAYER_SPEED

        new_x = self.x() + dx * speed * dt
        new_y = self.y() + dy * speed * dt
        new_x = max(ARENA_MARGIN, min(WORLD_W - ARENA_MARGIN, new_x))
        new_y = max(ARENA_MARGIN, min(WORLD_H - ARENA_MARGIN, new_y))
        self.setPos(new_x, new_y)

        # Flicker while invulnerable so the player gets clear feedback.
        if self.is_invulnerable:
            self.setOpacity(0.5 if int(self._invuln_remaining * 12) % 2 == 0 else 1.0)
        else:
            self.setOpacity(1.0)
