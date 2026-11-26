"""Collision helpers.

circle_collide() is a pure function (easy to unit test). SpatialGrid gives a
simple uniform-grid broadphase so checking "which enemies are near this
bullet" doesn't require comparing every bullet against every enemy.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Hashable, Iterable, List, Tuple

from PySide6.QtCore import QPointF


def circle_collide(ax: float, ay: float, a_radius: float, bx: float, by: float, b_radius: float) -> bool:
    """True if two circles (given by center + radius) overlap."""
    dx = ax - bx
    dy = ay - by
    radius_sum = a_radius + b_radius
    return (dx * dx + dy * dy) <= (radius_sum * radius_sum)


def distance_sq(ax: float, ay: float, bx: float, by: float) -> float:
    dx = ax - bx
    dy = ay - by
    return dx * dx + dy * dy


class SpatialGrid:
    """A simple uniform grid broadphase.

    Entities are re-inserted every frame (cheap: a dict clear + N inserts),
    which is far less work than an O(n^2) pairwise scan once entity counts
    grow past a few dozen.
    """

    def __init__(self, cell_size: float = 96.0) -> None:
        self._cell_size = cell_size
        self._cells: dict[Tuple[int, int], list] = defaultdict(list)

    def clear(self) -> None:
        self._cells.clear()

    def _cell_of(self, x: float, y: float) -> Tuple[int, int]:
        return (int(x // self._cell_size), int(y // self._cell_size))

    def insert(self, obj, x: float, y: float) -> None:
        self._cells[self._cell_of(x, y)].append(obj)

    def query_nearby(self, x: float, y: float, radius: float) -> Iterable:
        """Yields every object in cells overlapping a square of side 2*radius
        centered at (x, y). Callers still do an exact circle check afterward.
        """
        cell_radius = int(radius // self._cell_size) + 1
        cx, cy = self._cell_of(x, y)
        for gx in range(cx - cell_radius, cx + cell_radius + 1):
            for gy in range(cy - cell_radius, cy + cell_radius + 1):
                bucket = self._cells.get((gx, gy))
                if bucket:
                    yield from bucket
