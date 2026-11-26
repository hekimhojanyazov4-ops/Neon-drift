"""Central configuration and constants for Neon Drift Arena.

Keeping every tunable value here avoids magic numbers scattered through the
codebase and makes balancing the game a one-file job.
"""
from __future__ import annotations

APP_NAME = "NeonDriftArena"
ORG_NAME = "ClaudeGames"

# --- Display -----------------------------------------------------------
SCREEN_W = 1280
SCREEN_H = 720
FPS = 60
TICK_MS = int(1000 / FPS)

# --- World ---------------------------------------------------------------
WORLD_W = 2400
WORLD_H = 1800
ARENA_MARGIN = 40  # keep entities this far from the hard world border

# --- Player ---------------------------------------------------------------
PLAYER_RADIUS = 18.0
PLAYER_SPEED = 260.0            # px/s
PLAYER_MAX_HEALTH = 100.0
PLAYER_SHOOT_COOLDOWN = 0.18    # seconds between shots
PLAYER_INVULN_ON_HIT = 0.6      # i-frames after taking damage

DASH_SPEED_MULT = 3.2
DASH_DURATION = 0.16
DASH_COOLDOWN = 1.1

# --- Enemies ---------------------------------------------------------------
ENEMY_RADIUS = 16.0
ENEMY_BASE_HEALTH = 30.0
ENEMY_BASE_SPEED = 90.0
ENEMY_SPEED_VARIANCE = 40.0
ENEMY_CONTACT_DAMAGE = 12.0
ENEMY_CONTACT_COOLDOWN = 0.5
ENEMY_SCORE_VALUE = 25

SPAWN_INTERVAL_START = 1.8      # seconds between spawns at t=0
SPAWN_INTERVAL_MIN = 0.45       # fastest spawn rate reached late-game
SPAWN_RAMP_SECONDS = 120.0      # time to reach minimum spawn interval
ENEMIES_PER_SPAWN_RAMP = 60.0   # time after which spawns add +1 enemy/wave

# --- Projectiles -----------------------------------------------------------
PROJECTILE_RADIUS = 5.0
PROJECTILE_SPEED = 620.0
PROJECTILE_DAMAGE = 18.0
PROJECTILE_LIFETIME = 1.4
PROJECTILE_POOL_SIZE = 64

# --- Particles ---------------------------------------------------------------
PARTICLE_POOL_SIZE = 160
PARTICLE_LIFETIME = 0.45
PARTICLE_SPEED_MIN = 40.0
PARTICLE_SPEED_MAX = 220.0

# --- Pickups -----------------------------------------------------------
PICKUP_RADIUS = 10.0
PICKUP_HEAL_AMOUNT = 25.0
PICKUP_SPAWN_INTERVAL = 9.0
PICKUP_LIFETIME = 12.0

# --- Win/Lose -----------------------------------------------------------
WIN_TIME_SECONDS = 180.0  # survive 3 minutes to win

# --- Camera -----------------------------------------------------------
CAMERA_LERP = 6.0          # higher = snappier follow
SHAKE_DECAY = 6.0

# --- Colors (neon / vector placeholder art style) -----------------------
COLOR_BG = "#0a0e1a"
COLOR_GRID = "#131a2b"
COLOR_PLAYER = "#39f2ff"
COLOR_PLAYER_OUTLINE = "#aafbff"
COLOR_ENEMY = "#ff3b7f"
COLOR_ENEMY_OUTLINE = "#ffb3cf"
COLOR_PROJECTILE = "#ffe84d"
COLOR_PICKUP = "#39ff8f"
COLOR_PARTICLE = "#ff9d39"
COLOR_HUD_TEXT = "#eafcff"
COLOR_HEALTH_OK = "#39ff8f"
COLOR_HEALTH_LOW = "#ff3b3b"

# --- Audio -----------------------------------------------------------
SFX_SHOOT = "shoot.wav"
SFX_HIT = "hit.wav"
SFX_PICKUP = "pickup.wav"
SFX_EXPLOSION = "explosion.wav"
MUSIC_GAMEPLAY = "gameplay_loop.mp3"
MUSIC_MENU = "menu_loop.mp3"

DEFAULT_MASTER_VOLUME = 0.7
