"""Enemy entity. Spawned fresh per wave (not pooled - counts stay modest
enough, and enemies carry more persistent per-instance state than bullets)."""
from __future__ import annotations

import math
import random

from PySide6.QtCore import QRectF
from PySide6.QtGui import QBrush, QColor, QPen, QPolygonF
from PySide6.QtCore import QPointF
from PySide6.QtWidgets import QGraphicsPolygonItem

from game.config import (
    ENEMY_RADIUS,
    ENEMY_BASE_HEALTH,
    ENEMY_BASE_SPEED,
    ENEMY_SPEED_VARIANCE,
    ENEMY_CONTACT_COOLDOWN,
    COLOR_ENEMY,
    COLOR_ENEMY_OUTLINE,
)


class Enemy(QGraphicsPolygonItem):
    def __init__(self, x: float, y: float, health_mult: float = 1.0) -> None:
        r = ENEMY_RADIUS
        poly = QPolygonF([
            QPointF(r, 0),
            QPointF(-r * 0.7, r * 0.8),
            QPointF(-r * 0.7, -r * 0.8),
        ])
        super().__init__(poly)
        self.setBrush(QBrush(QColor(COLOR_ENEMY)))
        self.setPen(QPen(QColor(COLOR_ENEMY_OUTLINE), 2))
        self.setPos(x, y)
        self.setZValue(4)

        self.radius = r
        self.max_health = ENEMY_BASE_HEALTH * health_mult
        self.health = self.max_health
        self.speed = ENEMY_BASE_SPEED + random.uniform(-ENEMY_SPEED_VARIANCE, ENEMY_SPEED_VARIANCE)
        self.speed = max(40.0, self.speed)
        self.contact_cooldown_remaining = 0.0
        self.alive = True
        self._flash_time = 0.0

    def take_damage(self, amount: float) -> bool:
        """Returns True if this hit killed the enemy."""
        self.health -= amount
        self._flash_time = 0.08
        if self.health <= 0:
            self.alive = False
            return True
        return False

    def can_deal_contact_damage(self) -> bool:
        return self.contact_cooldown_remaining <= 0

    def register_contact_hit(self) -> None:
        self.contact_cooldown_remaining = ENEMY_CONTACT_COOLDOWN

    def update(self, dt: float, target_x: float, target_y: float) -> None:
        if self.contact_cooldown_remaining > 0:
            self.contact_cooldown_remaining -= dt

        dx = target_x - self.x()
        dy = target_y - self.y()
        dist = math.hypot(dx, dy)
        if dist > 1e-3:
            angle = math.atan2(dy, dx)
            self.setRotation(math.degrees(angle))
            step = min(self.speed * dt, dist)
            self.setPos(self.x() + math.cos(angle) * step, self.y() + math.sin(angle) * step)

        if self._flash_time > 0:
            self._flash_time -= dt
            self.setBrush(QBrush(QColor("#ffffff")))
        else:
            self.setBrush(QBrush(QColor(COLOR_ENEMY)))
