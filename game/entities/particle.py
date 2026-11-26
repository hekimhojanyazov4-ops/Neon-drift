"""Pooled particle effect (used for hit sparks and death bursts).

Particles are allocated once (POOL_SIZE of them) and reused via an
active-flag, avoiding per-frame object churn as required by the spec.
"""
from __future__ import annotations

import math
import random
from typing import List

from PySide6.QtCore import QRectF
from PySide6.QtGui import QBrush, QColor, QPen
from PySide6.QtWidgets import QGraphicsEllipseItem

from game.config import (
    PARTICLE_LIFETIME,
    PARTICLE_SPEED_MAX,
    PARTICLE_SPEED_MIN,
    PARTICLE_POOL_SIZE,
    COLOR_PARTICLE,
)


class Particle(QGraphicsEllipseItem):
    def __init__(self) -> None:
        super().__init__(QRectF(-3, -3, 6, 6))
        self.setPen(QPen(0))
        self.setBrush(QBrush(QColor(COLOR_PARTICLE)))
        self.active = False
        self.vx = 0.0
        self.vy = 0.0
        self.life_remaining = 0.0
        self.life_total = PARTICLE_LIFETIME
        self.setVisible(False)
        self.setZValue(5)

    def spawn(self, x: float, y: float, color: str = COLOR_PARTICLE) -> None:
        angle = random.uniform(0, 6.28318)
        speed = random.uniform(PARTICLE_SPEED_MIN, PARTICLE_SPEED_MAX)
        self.vx = speed * math.cos(angle)
        self.vy = speed * math.sin(angle)
        self.life_total = PARTICLE_LIFETIME
        self.life_remaining = PARTICLE_LIFETIME
        self.setBrush(QBrush(QColor(color)))
        self.setPos(x, y)
        self.active = True
        self.setVisible(True)
        self.setOpacity(1.0)

    def update(self, dt: float) -> None:
        if not self.active:
            return
        self.life_remaining -= dt
        if self.life_remaining <= 0:
            self.active = False
            self.setVisible(False)
            return
        self.setPos(self.x() + self.vx * dt, self.y() + self.vy * dt)
        self.setOpacity(max(0.0, self.life_remaining / self.life_total))


class ParticlePool:
    def __init__(self, scene) -> None:
        self._particles: List[Particle] = []
        for _ in range(PARTICLE_POOL_SIZE):
            p = Particle()
            scene.addItem(p)
            self._particles.append(p)

    def burst(self, x: float, y: float, count: int = 10, color: str = COLOR_PARTICLE) -> None:
        spawned = 0
        for p in self._particles:
            if spawned >= count:
                break
            if not p.active:
                p.spawn(x, y, color)
                spawned += 1

    def update(self, dt: float) -> None:
        for p in self._particles:
            if p.active:
                p.update(dt)
