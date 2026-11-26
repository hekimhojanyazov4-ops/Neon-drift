"""Top-level application window: a QStackedWidget scene manager that wires
Menu, Gameplay, Settings, and Game Over scenes together.
"""
from __future__ import annotations

import os

from PySide6.QtWidgets import QMainWindow, QStackedWidget

from game.config import APP_NAME, SCREEN_W, SCREEN_H
from game.systems.save_system import SaveSystem
from game.systems.audio_system import AudioSystem
from game.systems.asset_loader import AssetLoader
from game.scenes.menu_scene import MenuScene
from game.scenes.settings_scene import SettingsScene
from game.scenes.game_scene import GameScene
from game.scenes.game_over_scene import GameOverScene


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(SCREEN_W, SCREEN_H)
        self.setMinimumSize(960, 600)

        resources_dir = os.path.join(os.path.dirname(__file__), "resources")
        assets_dir = os.path.join(resources_dir, "assets")
        audio_dir = os.path.join(resources_dir, "audio")

        self._save_system = SaveSystem()
        self._audio_system = AudioSystem(audio_dir)
        self._asset_loader = AssetLoader(assets_dir)

        startup_data = self._save_system.load()
        self._audio_system.set_master_volume(startup_data.settings.master_volume)
        self._audio_system.set_muted(startup_data.settings.muted)

        self._stack = QStackedWidget(self)
        self.setCentralWidget(self._stack)

        self._menu_scene = MenuScene(self._save_system)
        self._settings_scene = SettingsScene(self._save_system, self._audio_system)
        self._game_scene = GameScene(self._save_system, self._audio_system, self._asset_loader)
        self._game_over_scene = GameOverScene()

        for widget in (self._menu_scene, self._settings_scene, self._game_scene, self._game_over_scene):
            self._stack.addWidget(widget)

        self._menu_scene.play_requested.connect(self._start_game)
        self._menu_scene.settings_requested.connect(self._open_settings)
        self._menu_scene.quit_requested.connect(self.close)

        self._settings_scene.back_requested.connect(self._open_menu)

        self._game_scene.game_over.connect(self._on_game_over)
        self._game_scene.menu_requested.connect(self._open_menu)

        self._game_over_scene.restart_requested.connect(self._start_game)
        self._game_over_scene.menu_requested.connect(self._open_menu)

        self._open_menu()

    # ------------------------------------------------------------------
    def _open_menu(self) -> None:
        self._menu_scene.refresh()
        self._stack.setCurrentWidget(self._menu_scene)

    def _open_settings(self) -> None:
        self._settings_scene.load_from_save()
        self._stack.setCurrentWidget(self._settings_scene)

    def _start_game(self) -> None:
        self._stack.setCurrentWidget(self._game_scene)
        self._game_scene.start()

    def _on_game_over(self, won: bool, score: int) -> None:
        high_score = self._save_system.update_high_score(score)
        self._game_over_scene.show_result(won, score, high_score)
        self._stack.setCurrentWidget(self._game_over_scene)

    def closeEvent(self, event) -> None:
        self._game_scene.stop()
        super().closeEvent(event)
