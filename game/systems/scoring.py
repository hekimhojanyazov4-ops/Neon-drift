"""Pure scoring helpers (no Qt dependency -> trivial to unit test)."""
from __future__ import annotations

from game.config import ENEMY_SCORE_VALUE


def score_for_kill(combo: int = 1) -> int:
    """Score awarded for a single enemy kill, with a small combo bonus.

    combo: number of consecutive kills within the combo window (>=1).
    """
    combo = max(1, combo)
    bonus = min(combo - 1, 10) * 5  # bonus caps at +50
    return ENEMY_SCORE_VALUE + bonus


def score_for_survival(seconds_survived: float) -> int:
    """Slow trickle of score for simply staying alive."""
    return int(seconds_survived) * 1  # 1 point per second survived


def total_score(kills: int, seconds_survived: float, combo_bonus_points: int = 0) -> int:
    base = kills * ENEMY_SCORE_VALUE
    return base + combo_bonus_points + score_for_survival(seconds_survived)
