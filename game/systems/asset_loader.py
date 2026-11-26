"""Asset loading with caching and procedural placeholder fallback.

Since this prototype ships without binary art assets, every pixmap is drawn
procedurally with QPainter. The same API would transparently load a real file
from disk if one existed at the given path, so swapping in real art later
requires no code changes - just drop files into resources/assets/.
"""
from __future__ import annotations

import os
from typing import Dict, Tuple

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPixmap, QPainter, QColor, QPen, QBrush, QPolygonF
from PySide6.QtCore import QPointF


class AssetLoader:
    """Loads pixmaps from disk when available, otherwise synthesizes one.

    All results are cached by a cache key so repeated calls (e.g. one per
    spawned enemy) are cheap pixmap lookups rather than repeated QPainter work.
    """

    def __init__(self, assets_dir: str) -> None:
        self._assets_dir = assets_dir
        self._cache: Dict[str, QPixmap] = {}

    def _path(self, filename: str) -> str:
        return os.path.join(self._assets_dir, filename)

    def load_pixmap(self, filename: str) -> QPixmap | None:
        """Attempt to load a real asset from disk. Returns None if missing."""
        full_path = self._path(filename)
        if os.path.isfile(full_path):
            pixmap = QPixmap(full_path)
            if not pixmap.isNull():
                return pixmap
        return None

    def get_or_create(self, cache_key: str, filename: str | None, factory) -> QPixmap:
        """Return a cached pixmap, loading from disk or building via factory().

        factory is a zero-arg callable that returns a QPixmap when no file is
        found on disk - used to draw the procedural placeholder shape.
        """
        if cache_key in self._cache:
            return self._cache[cache_key]

        pixmap: QPixmap | None = None
        if filename:
            pixmap = self.load_pixmap(filename)
        if pixmap is None:
            pixmap = factory()
        self._cache[cache_key] = pixmap
        return pixmap

    # ------------------------------------------------------------------
    # Procedural placeholder generators
    # ------------------------------------------------------------------
    @staticmethod
    def make_circle_pixmap(diameter: int, fill: str, outline: str, glow: bool = True) -> QPixmap:
        pad = 6 if glow else 2
        size = diameter + pad * 2
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if glow:
            glow_color = QColor(fill)
            glow_color.setAlpha(70)
            painter.setBrush(QBrush(glow_color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(0, 0, size, size)
        painter.setBrush(QBrush(QColor(fill)))
        painter.setPen(QPen(QColor(outline), 2))
        painter.drawEllipse(pad, pad, diameter, diameter)
        painter.end()
        return pixmap

    @staticmethod
    def make_triangle_pixmap(size_px: int, fill: str, outline: str) -> QPixmap:
        pixmap = QPixmap(size_px, size_px)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        poly = QPolygonF([
            QPointF(size_px * 0.5, 0),
            QPointF(size_px, size_px),
            QPointF(0, size_px),
        ])
        painter.setBrush(QBrush(QColor(fill)))
        painter.setPen(QPen(QColor(outline), 2))
        painter.drawPolygon(poly)
        painter.end()
        return pixmap

    @staticmethod
    def make_grid_background(tile: int, size: Tuple[int, int], bg: str, grid: str) -> QPixmap:
        w, h = size
        pixmap = QPixmap(w, h)
        pixmap.fill(QColor(bg))
        painter = QPainter(pixmap)
        pen = QPen(QColor(grid))
        pen.setWidth(1)
        painter.setPen(pen)
        x = 0
        while x <= w:
            painter.drawLine(x, 0, x, h)
            x += tile
        y = 0
        while y <= h:
            painter.drawLine(0, y, w, y)
            y += tile
        painter.end()
        return pixmap
