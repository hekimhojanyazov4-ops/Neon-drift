# Neon Drift Arena

A complete, playable 2D top-down arena survival shooter built **entirely on PySide6 (Qt6)** —
rendering, input, UI, audio and the game loop all use Qt APIs. No Pygame, no SDL, no external
game engine.

Survive escalating waves of neon enemies for **3 minutes** to win. Shoot, dash, grab health
pickups, and chase a high score.

## Quick start

```bash
pip install -r requirements.txt
python main.py
```

Requires Python 3.10+ and a system with Qt6 multimedia support (for audio; the game runs fine
even without any audio backend available — see "Audio" below).

## Controls

| Action        | Input              |
|---------------|--------------------|
| Move          | `W A S D` or arrow keys |
| Aim           | Mouse              |
| Shoot         | Left mouse button (hold to full-auto) |
| Dash          | `Space`            |
| Pause / Resume| `Esc`              |

## Win / lose conditions

- **Lose:** your health reaches 0 → Game Over screen with your score.
- **Win:** survive 180 seconds (3:00) → Victory screen.
- Your score is always compared against the saved high score; a new record is persisted.

## Architecture overview

```
main.py                     Entry point: creates QApplication + MainWindow
game/
  config.py                 All tunable constants (speeds, damage, colors, timings)
  app.py                    MainWindow: QStackedWidget scene manager wiring everything together
  scenes/
    menu_scene.py            Main Menu (Play / Settings / Quit)
    game_scene.py            Gameplay: QGraphicsView/Scene, 60 FPS loop, spawning, collisions
    pause_overlay.py         Semi-transparent overlay widget shown on top of gameplay when paused
    game_over_scene.py       Game Over / Victory screen with score + high score
    settings_scene.py        Volume slider + mute toggle, persisted immediately
  entities/
    player.py                Player: movement, mouse aim, dash w/ cooldown, health w/ i-frames
    enemy.py                 Enemy: chases the player, contact damage, flash-on-hit
    projectile.py            Pooled bullets (fixed-size pool, no per-shot allocation)
    pickup.py                Health pickup: bobbing animation, despawns after a lifetime
    particle.py               Pooled particles for hit sparks / death bursts
  systems/
    input_system.py          Tracks pressed keys + mouse state (fed by GameView's Qt events)
    collision_system.py      circle_collide() pure function + SpatialGrid uniform-grid broadphase
    audio_system.py          QSoundEffect (SFX) + QMediaPlayer/QAudioOutput (music) wrapper
    save_system.py           JSON persistence in QStandardPaths.AppDataLocation
    asset_loader.py          QPixmap cache; draws procedural placeholder art when files are missing
    camera.py                Smooth camera follow (QGraphicsView.centerOn) + screen shake
    scoring.py                Pure scoring functions (no Qt dependency → easy to unit test)
  ui/
    hud.py                   Score / health bar / survival timer, overlaid on the viewport
    widgets.py                Shared NeonButton and HealthBar styled widgets
  resources/
    assets/                  Drop real .png/.svg art here (see "Replacing assets")
    audio/                   Drop real .wav (SFX) / .mp3 (music) files here
    fonts/                   Optional custom fonts
tests/
  test_save_system.py        Round-trip save/load, corrupt-file fallback, high-score logic
  test_scoring.py             Combo bonus, survival score, totals
  test_collision.py           circle_collide edge cases + SpatialGrid broadphase
```

### Why this structure?

- **`config.py` as the single source of truth** for numbers means balancing the game (enemy
  speed, spawn rate, dash cooldown, etc.) never requires hunting through multiple files.
- **`systems/` vs `entities/` vs `scenes/`** separates *how things behave* (an Enemy moving
  toward the player) from *game-wide services* (collision broadphase, audio, saving) from
  *screens* (menu, gameplay, pause, game over). Each can be tested or modified independently.
- **Object pooling** (`ProjectilePool`, `ParticlePool`) avoids allocating/destroying dozens of
  `QGraphicsItem`s every frame — bullets and particles are pre-allocated once and recycled via
  an `active` flag.
- **`SpatialGrid`** gives collision checks a cheap broadphase so projectile-vs-enemy checks don't
  degrade to O(n²) as enemy counts climb late-game.
- **Pure functions for scoring/collision math** (no Qt types) make unit testing fast and free of
  a `QApplication` dependency.

## Replacing placeholder art/audio with real assets

This prototype ships with **no binary art/audio files** — every sprite (player, enemies,
bullets, pickups, background grid) is drawn procedurally at runtime via `AssetLoader` using
`QPainter`, and every audio call is wired up but silently no-ops if the file is missing (a
warning is logged once per missing file).

To use real assets:

1. Drop image files into `game/resources/assets/` (e.g. `player.png`, `enemy.png`).
2. Drop audio into `game/resources/audio/`: `shoot.wav`, `hit.wav`, `pickup.wav`,
   `explosion.wav` (short SFX) and `gameplay_loop.mp3` / `menu_loop.mp3` (looping music). See
   the filenames referenced in `game/config.py` (`SFX_*`, `MUSIC_*`).
3. `AssetLoader.get_or_create()` and `AudioSystem` already check for a file on disk before
   falling back to a placeholder/no-op — no code changes needed, just add the files.

## Running tests

```bash
pip install -r requirements.txt
pytest
```

Tests cover save/load persistence, scoring math, and collision helpers — all pure logic that
doesn't require spinning up a `QApplication` or a visible window.

## Packaging with PyInstaller (Windows)

```bash
pip install pyinstaller
pyinstaller --noconfirm --windowed --onefile --name "NeonDriftArena" ^
    --add-data "game/resources;game/resources" ^
    main.py
```

The resulting executable will be in `dist/NeonDriftArena.exe`. On macOS/Linux, replace the
`--add-data` separator `;` with `:`.

> Note: if you add real audio files, make sure `PySide6.QtMultimedia` plugins are bundled —
> PyInstaller usually picks these up automatically from the `PySide6` package, but if music/SFX
> is silent in the packaged build, add `--collect-all PySide6` to the command above.

## Audio on headless / minimal-audio machines

`AudioSystem` wraps `QMediaPlayer`/`QAudioOutput`/`QSoundEffect` construction in `try/except`
and falls back to a silent "audio disabled" mode if the host has no usable audio backend at
all (as opposed to just a missing sound *file*, which is handled separately and silently per
call). This matters on CI runners, minimal containers, or VMs with no sound device configured.
On a normal Windows/macOS/Linux desktop with working audio hardware, this path is never taken
and music/SFX play normally.

## Known limitations / next steps

This is a complete, playable vertical slice (menu → gameplay → pause → game over → restart).
Natural next steps if extending it further:
- Multiple enemy archetypes (ranged enemies, tanky enemies, splitting enemies)
- A proper sprite-sheet animation system for the asset loader's placeholder shapes
- Gamepad support via `QtGamepad`/`QtInputSupport`
- A level/wave-select screen and persistent unlocks
- Local leaderboard with multiple score entries instead of a single high score
