"""Gameplay scene: the QGraphicsView/Scene world, the 60 FPS game loop, enemy
spawning, collision resolution, and the pause overlay living on top of it.
"""
from __future__ import annotations

import math
import os
import random

from PySide6.QtCore import Qt, QPointF, QRectF, QTimer, QElapsedTimer, Signal
from PySide6.QtGui import QKeyEvent, QMouseEvent, QBrush, QPainter
from PySide6.QtWidgets import QGraphicsScene, QGraphicsView, QWidget, QVBoxLayout

from game.config import (
    SCREEN_W, SCREEN_H, TICK_MS, WORLD_W, WORLD_H,
    PLAYER_SHOOT_COOLDOWN, PROJECTILE_DAMAGE,
    ENEMY_CONTACT_DAMAGE, ENEMY_SCORE_VALUE,
    SPAWN_INTERVAL_START, SPAWN_INTERVAL_MIN, SPAWN_RAMP_SECONDS, ENEMIES_PER_SPAWN_RAMP,
    PICKUP_SPAWN_INTERVAL, PICKUP_HEAL_AMOUNT, WIN_TIME_SECONDS,
    COLOR_BG, COLOR_ENEMY, COLOR_PICKUP, COLOR_PLAYER,
    SFX_SHOOT, SFX_HIT, SFX_PICKUP, SFX_EXPLOSION, MUSIC_GAMEPLAY,
)
from game.entities.player import Player
from game.entities.enemy import Enemy
from game.entities.pickup import Pickup
from game.entities.projectile import ProjectilePool
from game.entities.particle import ParticlePool
from game.systems.input_system import InputSystem
from game.systems.collision_system import SpatialGrid, circle_collide
from game.systems.camera import Camera
from game.systems.scoring import score_for_kill, score_for_survival
from game.systems.save_system import SaveSystem
from game.systems.audio_system import AudioSystem
from game.systems.asset_loader import AssetLoader
from game.ui.hud import Hud
from game.scenes.pause_overlay import PauseOverlay


class GameView(QGraphicsView):
    """QGraphicsView subclass that forwards raw input events to InputSystem."""

    escape_pressed = Signal()

    def __init__(self, scene: QGraphicsScene, input_system: InputSystem, parent=None) -> None:
        super().__init__(scene, parent)
        self._input = input_system
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.BoundingRectViewportUpdate)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.isAutoRepeat():
            return
        if event.key() == Qt.Key.Key_Escape:
            self.escape_pressed.emit()
            return
        self._input.key_pressed(event.key())

    def keyReleaseEvent(self, event: QKeyEvent) -> None:
        if event.isAutoRepeat():
            return
        self._input.key_released(event.key())

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        scene_pos = self.mapToScene(event.pos())
        self._input.set_mouse_pos(scene_pos)
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._input.set_mouse_down(True)
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._input.set_mouse_down(False)
        super().mouseReleaseEvent(event)

    def focusOutEvent(self, event) -> None:
        # Prevent "stuck key" bugs if the window loses focus mid-press.
        self._input.clear_keys()
        self._input.set_mouse_down(False)
        super().focusOutEvent(event)


class GameScene(QWidget):
    """Owns the whole gameplay loop and exposes signals for scene transitions."""

    game_over = Signal(bool, int)      # won, final_score
    menu_requested = Signal()

    def __init__(self, save_system: SaveSystem, audio_system: AudioSystem,
                 asset_loader: AssetLoader, parent=None) -> None:
        super().__init__(parent)
        self._save_system = save_system
        self._audio = audio_system
        self._assets = asset_loader

        self._scene = QGraphicsScene(0, 0, WORLD_W, WORLD_H, self)
        self._scene.setBackgroundBrush(self._build_background_brush())

        self._input = InputSystem()
        self._view = GameView(self._scene, self._input, self)
        self._view.escape_pressed.connect(self._toggle_pause)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._view)

        self._hud = Hud(self._view.viewport())
        self._hud.show()
        self._hud.raise_()
        self._pause_overlay = PauseOverlay(self._view.viewport())
        self._pause_overlay.hide()
        self._pause_overlay.resume_requested.connect(self._toggle_pause)
        self._pause_overlay.restart_requested.connect(self._on_restart_clicked)
        self._pause_overlay.menu_requested.connect(self._on_menu_clicked)

        self._timer = QTimer(self)
        self._timer.setInterval(TICK_MS)
        self._timer.timeout.connect(self._tick)
        self._clock = QElapsedTimer()

        self._paused = False
        self._ended = False
        self.reset_world()

    # ------------------------------------------------------------------
    def _build_background_brush(self) -> QBrush:
        pixmap = self._assets.get_or_create(
            "bg_grid", None,
            lambda: AssetLoader.make_grid_background(64, (640, 640), COLOR_BG, "#131a2b"),
        )
        return QBrush(pixmap)

    def reset_world(self) -> None:
        self._scene.clear()
        self._scene.setBackgroundBrush(self._build_background_brush())

        self._player = Player(WORLD_W / 2, WORLD_H / 2)
        self._scene.addItem(self._player)

        self._projectiles = ProjectilePool(self._scene)
        self._particles = ParticlePool(self._scene)
        self._enemies: list[Enemy] = []
        self._pickups: list[Pickup] = []

        self._grid = SpatialGrid(cell_size=96.0)

        self._elapsed = 0.0
        self._score = 0
        self._kills = 0
        self._shoot_cooldown_remaining = 0.0
        self._spawn_timer = 0.0
        self._pickup_timer = PICKUP_SPAWN_INTERVAL * 0.5
        self._combo = 0
        self._combo_timer = 0.0

        self._camera = Camera(self._view)
        self._camera.snap_to(self._player.pos())
        self._view.setSceneRect(0, 0, WORLD_W, WORLD_H)

        self._paused = False
        self._ended = False
        self._pause_overlay.hide()
        self._input.clear_keys()

    def start(self) -> None:
        self.reset_world()
        self._clock.start()
        self._timer.start()
        self._view.setFocus()
        self._audio.play_music(MUSIC_GAMEPLAY)

    def stop(self) -> None:
        self._timer.stop()
        self._audio.stop_music()

    # ------------------------------------------------------------------
    def _toggle_pause(self) -> None:
        if self._ended:
            return
        self._paused = not self._paused
        self._pause_overlay.setVisible(self._paused)
        if self._paused:
            self._pause_overlay.setGeometry(self._view.viewport().rect())
            self._pause_overlay.raise_()
            self._input.clear_keys()
        else:
            self._view.setFocus()

    def _on_restart_clicked(self) -> None:
        self.start()

    def _on_menu_clicked(self) -> None:
        self.stop()
        self.menu_requested.emit()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._hud.setGeometry(self._view.viewport().rect())
        self._pause_overlay.setGeometry(self._view.viewport().rect())

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------
    def _tick(self) -> None:
        dt = self._clock.restart() / 1000.0
        dt = min(dt, 0.05)  # clamp to avoid huge steps after a stall/breakpoint

        if self._paused or self._ended:
            return

        self._elapsed += dt
        self._update_player(dt)
        self._update_shooting(dt)
        self._spawn_enemies(dt)
        self._update_enemies(dt)
        self._spawn_pickups(dt)
        self._update_pickups(dt)
        self._projectiles.update(dt)
        self._particles.update(dt)
        self._resolve_collisions(dt)
        self._camera.update(self._player.pos(), dt)
        self._update_hud()
        self._check_end_conditions()

    def _update_player(self, dt: float) -> None:
        move = self._input.movement_vector()
        self._player.set_aim_toward(self._input.mouse_pos.x(), self._input.mouse_pos.y())

        if self._input.is_down(Qt.Key.Key_Space) and self._player.can_dash:
            self._player.start_dash(move.x(), move.y())

        self._player.update(dt, move.x(), move.y())

        if self._combo_timer > 0:
            self._combo_timer -= dt
            if self._combo_timer <= 0:
                self._combo = 0

    def _update_shooting(self, dt: float) -> None:
        if self._shoot_cooldown_remaining > 0:
            self._shoot_cooldown_remaining -= dt
        if self._input.mouse_down and self._shoot_cooldown_remaining <= 0:
            angle = self._player.aim_angle
            spawn_x = self._player.x() + math.cos(angle) * (self._player.radius + 4)
            spawn_y = self._player.y() + math.sin(angle) * (self._player.radius + 4)
            self._projectiles.spawn(spawn_x, spawn_y, angle, PROJECTILE_DAMAGE)
            self._shoot_cooldown_remaining = PLAYER_SHOOT_COOLDOWN
            self._audio.play_sfx(SFX_SHOOT)

    def _current_spawn_interval(self) -> float:
        progress = min(1.0, self._elapsed / SPAWN_RAMP_SECONDS)
        return SPAWN_INTERVAL_START + (SPAWN_INTERVAL_MIN - SPAWN_INTERVAL_START) * progress

    def _spawn_enemies(self, dt: float) -> None:
        self._spawn_timer -= dt
        if self._spawn_timer > 0:
            return
        self._spawn_timer = self._current_spawn_interval()

        enemies_this_wave = 1 + int(self._elapsed // ENEMIES_PER_SPAWN_RAMP)
        health_mult = 1.0 + 0.15 * (self._elapsed // 45.0)
        for _ in range(min(enemies_this_wave, 6)):
            self._enemies.append(self._spawn_single_enemy(health_mult))

    def _spawn_single_enemy(self, health_mult: float) -> Enemy:
        edge = random.choice(["top", "bottom", "left", "right"])
        if edge == "top":
            x, y = random.uniform(0, WORLD_W), -20
        elif edge == "bottom":
            x, y = random.uniform(0, WORLD_W), WORLD_H + 20
        elif edge == "left":
            x, y = -20, random.uniform(0, WORLD_H)
        else:
            x, y = WORLD_W + 20, random.uniform(0, WORLD_H)
        enemy = Enemy(x, y, health_mult=health_mult)
        self._scene.addItem(enemy)
        return enemy

    def _update_enemies(self, dt: float) -> None:
        px, py = self._player.x(), self._player.y()
        for enemy in self._enemies:
            enemy.update(dt, px, py)

    def _spawn_pickups(self, dt: float) -> None:
        self._pickup_timer -= dt
        if self._pickup_timer <= 0:
            self._pickup_timer = PICKUP_SPAWN_INTERVAL
            x = random.uniform(80, WORLD_W - 80)
            y = random.uniform(80, WORLD_H - 80)
            pickup = Pickup(x, y)
            self._scene.addItem(pickup)
            self._pickups.append(pickup)

    def _update_pickups(self, dt: float) -> None:
        still_alive = []
        for pickup in self._pickups:
            if pickup.update(dt):
                still_alive.append(pickup)
            else:
                self._scene.removeItem(pickup)
        self._pickups = still_alive

    # ------------------------------------------------------------------
    def _resolve_collisions(self, dt: float) -> None:
        self._grid.clear()
        for enemy in self._enemies:
            if enemy.alive:
                self._grid.insert(enemy, enemy.x(), enemy.y())

        # Projectiles vs enemies
        for proj in self._projectiles.active_projectiles():
            nearby = self._grid.query_nearby(proj.x(), proj.y(), proj.boundingRect().width())
            for enemy in nearby:
                if not enemy.alive:
                    continue
                if circle_collide(proj.x(), proj.y(), proj.boundingRect().width() / 2,
                                   enemy.x(), enemy.y(), enemy.radius):
                    killed = enemy.take_damage(proj.damage)
                    proj.deactivate()
                    self._particles.burst(proj.x(), proj.y(), count=6, color=COLOR_ENEMY)
                    self._audio.play_sfx(SFX_HIT)
                    if killed:
                        self._on_enemy_killed(enemy)
                    break

        # Enemies vs player
        for enemy in self._enemies:
            if not enemy.alive:
                continue
            if circle_collide(enemy.x(), enemy.y(), enemy.radius,
                               self._player.x(), self._player.y(), self._player.radius):
                if enemy.can_deal_contact_damage():
                    enemy.register_contact_hit()
                    died = self._player.take_damage(ENEMY_CONTACT_DAMAGE)
                    self._camera.shake(8.0)
                    self._particles.burst(self._player.x(), self._player.y(), count=5, color=COLOR_PLAYER)
                    if died:
                        self._end_game(won=False)
                        return

        # Player vs pickups
        for pickup in list(self._pickups):
            if circle_collide(pickup.x(), pickup.y(), pickup.radius,
                               self._player.x(), self._player.y(), self._player.radius):
                self._player.heal(PICKUP_HEAL_AMOUNT)
                self._particles.burst(pickup.x(), pickup.y(), count=8, color=COLOR_PICKUP)
                self._audio.play_sfx(SFX_PICKUP)
                self._scene.removeItem(pickup)
                self._pickups.remove(pickup)

        # Remove dead enemies from the live list (their graphics item is also removed).
        alive_enemies = []
        for enemy in self._enemies:
            if enemy.alive:
                alive_enemies.append(enemy)
            else:
                self._scene.removeItem(enemy)
        self._enemies = alive_enemies

    def _on_enemy_killed(self, enemy: Enemy) -> None:
        self._kills += 1
        self._combo += 1
        self._combo_timer = 2.0
        self._score += score_for_kill(self._combo)
        self._particles.burst(enemy.x(), enemy.y(), count=14, color=COLOR_ENEMY)
        self._audio.play_sfx(SFX_EXPLOSION)

    # ------------------------------------------------------------------
    def _update_hud(self) -> None:
        self._hud.update_hud(
            score=self._score + score_for_survival(self._elapsed),
            health_fraction=self._player.health / self._player.max_health,
            elapsed_seconds=self._elapsed,
            dash_ready=self._player.can_dash,
        )

    def _check_end_conditions(self) -> None:
        if self._elapsed >= WIN_TIME_SECONDS:
            self._end_game(won=True)

    def _end_game(self, won: bool) -> None:
        if self._ended:
            return
        self._ended = True
        self.stop()
        final_score = self._score + score_for_survival(self._elapsed)
        self.game_over.emit(won, final_score)
