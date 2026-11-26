"""Tests for SaveSystem: round-trip persistence and high-score logic.

These tests inject a tmp_path directory instead of the real Qt
AppDataLocation, so they do not touch the developer's real save file and do
not require a running QApplication.
"""
import json
import os

from game.systems.save_system import SaveSystem, SaveData, GameSettings


def test_load_returns_defaults_when_no_file_exists(tmp_path):
    save = SaveSystem(app_data_dir=str(tmp_path))
    data = save.load()
    assert data.high_score == 0
    assert data.settings.master_volume == GameSettings().master_volume
    assert data.settings.muted is False


def test_save_then_load_round_trip(tmp_path):
    save = SaveSystem(app_data_dir=str(tmp_path))
    data = SaveData(high_score=1234, settings=GameSettings(master_volume=0.3, muted=True))
    save.save(data)

    assert os.path.isfile(save.file_path)
    reloaded = save.load()
    assert reloaded.high_score == 1234
    assert reloaded.settings.master_volume == 0.3
    assert reloaded.settings.muted is True


def test_update_high_score_only_updates_when_beaten(tmp_path):
    save = SaveSystem(app_data_dir=str(tmp_path))
    save.save(SaveData(high_score=500))

    result = save.update_high_score(200)
    assert result == 500  # lower score should not overwrite

    result = save.update_high_score(900)
    assert result == 900
    assert save.load().high_score == 900


def test_corrupt_file_falls_back_to_defaults(tmp_path):
    save = SaveSystem(app_data_dir=str(tmp_path))
    os.makedirs(tmp_path, exist_ok=True)
    with open(save.file_path, "w", encoding="utf-8") as fh:
        fh.write("{not valid json")

    data = save.load()
    assert data.high_score == 0
