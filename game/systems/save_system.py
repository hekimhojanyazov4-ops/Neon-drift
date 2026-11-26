"""Persistence for settings and high score.

Data is stored as JSON under the OS-appropriate application data directory
(QStandardPaths.AppDataLocation), never inside the project/install folder, so
it survives reinstalls and works with a read-only install directory.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, asdict
from typing import Any, Dict

from PySide6.QtCore import QStandardPaths

from game.config import APP_NAME, DEFAULT_MASTER_VOLUME


@dataclass
class GameSettings:
    master_volume: float = DEFAULT_MASTER_VOLUME
    muted: bool = False


@dataclass
class SaveData:
    high_score: int = 0
    settings: GameSettings = None  # set in __post_init__

    def __post_init__(self) -> None:
        if self.settings is None:
            self.settings = GameSettings()


def _data_from_dict(raw: Dict[str, Any]) -> SaveData:
    settings_raw = raw.get("settings", {}) or {}
    settings = GameSettings(
        master_volume=float(settings_raw.get("master_volume", DEFAULT_MASTER_VOLUME)),
        muted=bool(settings_raw.get("muted", False)),
    )
    return SaveData(high_score=int(raw.get("high_score", 0)), settings=settings)


class SaveSystem:
    """Handles reading/writing the single save file for this game."""

    FILE_NAME = "savegame.json"

    def __init__(self, app_data_dir: str | None = None) -> None:
        # Allow dependency injection (used by tests) while defaulting to the
        # real, platform-correct Qt application data directory.
        self._dir = app_data_dir or QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppDataLocation
        )
        if not self._dir:
            # Extremely defensive fallback; should not normally happen.
            self._dir = os.path.join(os.path.expanduser("~"), f".{APP_NAME}")

    @property
    def file_path(self) -> str:
        return os.path.join(self._dir, self.FILE_NAME)

    def load(self) -> SaveData:
        try:
            with open(self.file_path, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
            return _data_from_dict(raw)
        except (FileNotFoundError, json.JSONDecodeError, OSError, ValueError):
            return SaveData()

    def save(self, data: SaveData) -> None:
        os.makedirs(self._dir, exist_ok=True)
        payload = {
            "high_score": data.high_score,
            "settings": asdict(data.settings),
        }
        tmp_path = self.file_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        os.replace(tmp_path, self.file_path)

    def update_high_score(self, candidate: int) -> int:
        """Persist candidate as the new high score if it beats the stored one.

        Returns the resulting (possibly unchanged) high score.
        """
        data = self.load()
        if candidate > data.high_score:
            data.high_score = candidate
            self.save(data)
        return data.high_score
