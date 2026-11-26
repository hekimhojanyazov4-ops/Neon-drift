from game.systems.scoring import score_for_kill, score_for_survival, total_score
from game.config import ENEMY_SCORE_VALUE


def test_score_for_kill_base_value_with_no_combo():
    assert score_for_kill(combo=1) == ENEMY_SCORE_VALUE


def test_score_for_kill_increases_with_combo():
    base = score_for_kill(combo=1)
    combo5 = score_for_kill(combo=5)
    assert combo5 > base


def test_score_for_kill_combo_bonus_is_capped():
    combo_11 = score_for_kill(combo=11)
    combo_50 = score_for_kill(combo=50)
    assert combo_11 == combo_50  # bonus caps at combo-1=10


def test_score_for_survival_is_one_point_per_second():
    assert score_for_survival(10.9) == 10
    assert score_for_survival(0) == 0


def test_total_score_combines_kills_survival_and_bonus():
    result = total_score(kills=4, seconds_survived=30, combo_bonus_points=15)
    expected = 4 * ENEMY_SCORE_VALUE + 15 + 30
    assert result == expected
