"""Pooled projectile entity. See ParticlePool for the pooling rationale."""
from __future__ import annotations

import math
from typing import List, Optional

from PySide6.QtCore import QRectF
from PySide6.QtGui import QBrush, QColor, QPen
from PySide6.QtWidgets import QGraphicsEllipseItem

from game.config import (
    PROJECTILE_RADIUS,
    PROJECTILE_SPEED,
    PROJECTILE_LIFETIME,
    PROJECTILE_POOL_SIZE,
    COLOR_PROJECTILE,
)


class Projectile(QGraphicsEllipseItem):
    def __init__(self) -> None:
        r = PROJECTILE_RADIUS
        super().__init__(QRectF(-r, -r, 2 * r, 2 * r))
        self.setBrush(QBrush(QColor(COLOR_PROJECTILE)))
        self.setPen(QPen(0))
        self.active = False
        self.vx = 0.0
        self.vy = 0.0
        self.life_remaining = 0.0
        self.damage = 0.0
        self.setVisible(False)
        self.setZValue(4)

    def fire(self, x: float, y: float, angle_rad: float, damage: float) -> None:
        self.vx = math.cos(angle_rad) * PROJECTILE_SPEED
        self.vy = math.sin(angle_rad) * PROJECTILE_SPEED
        self.damage = damage
        self.life_remaining = PROJECTILE_LIFETIME
        self.setPos(x, y)
        self.active = True
        self.setVisible(True)

    def deactivate(self) -> None:
        self.active = False
        self.setVisible(False)

    def update(self, dt: float) -> bool:
        """Advances the projectile. Returns False if it expired this frame."""
        if not self.active:
            return True
        self.life_remaining -= dt
        if self.life_remaining <= 0:
            self.deactivate()
            return False
        self.setPos(self.x() + self.vx * dt, self.y() + self.vy * dt)
        return True


class ProjectilePool:
    def __init__(self, scene) -> None:
        self._pool: List[Projectile] = []
        for _ in range(PROJECTILE_POOL_SIZE):
            proj = Projectile()
            scene.addItem(proj)
            self._pool.append(proj)

    def spawn(self, x: float, y: float, angle_rad: float, damage: float) -> Optional[Projectile]:
        for proj in self._pool:
            if not proj.active:
                proj.fire(x, y, angle_rad, damage)
                return proj
        return None  # pool exhausted; simply drop the shot

    def active_projectiles(self) -> List[Projectile]:
        return [p for p in self._pool if p.active]

    def update(self, dt: float) -> None:
        for p in self._pool:
            if p.active:
                p.update(dt)
