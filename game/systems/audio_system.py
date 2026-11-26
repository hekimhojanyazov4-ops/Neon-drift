"""Audio playback: short SFX via QSoundEffect, music via QMediaPlayer.

Missing audio files are handled gracefully: the system simply no-ops (and
logs a one-time warning) instead of raising, so the game is fully playable
silently even if resources/audio/ is empty - which it is in this prototype.
"""
from __future__ import annotations

import os
import logging
from typing import Dict, Optional

from PySide6.QtCore import QUrl, QObject
from PySide6.QtMultimedia import QSoundEffect, QMediaPlayer, QAudioOutput

logger = logging.getLogger(__name__)


class AudioSystem(QObject):
    """Audio playback that degrades to a silent no-op if the host machine has
    no usable audio backend at all (not just missing files).

    Most of the time the only failure mode is a missing *file*, which is
    handled per-call below. But on some headless/stripped-down machines (CI
    runners, minimal containers, VMs with no sound device configured) the
    underlying Qt Multimedia backend itself can be unavailable. Where that
    surfaces as a Python exception, we catch it here and fall back to
    "audio unavailable" so the rest of the game keeps running normally; the
    game is fully playable with audio silently disabled. Note this cannot
    protect against a *native* crash in the multimedia backend itself (some
    exotic/misconfigured Linux audio stacks can abort the process before any
    Python exception is raised) - that is an environment issue outside what
    any Python-level guard can intercept, and is not expected on a normal
    Windows/macOS/Linux desktop with working audio.
    """

    def __init__(self, audio_dir: str, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self._audio_dir = audio_dir
        self._sfx_cache: Dict[str, QSoundEffect] = {}
        self._warned_missing: set[str] = set()

        self._master_volume = 0.7
        self._muted = False

        self._audio_available = True
        self._music_player: Optional[QMediaPlayer] = None
        self._music_output: Optional[QAudioOutput] = None
        try:
            self._music_player = QMediaPlayer(self)
            self._music_output = QAudioOutput(self)
            self._music_player.setAudioOutput(self._music_output)
            self._music_player.setLoops(QMediaPlayer.Loops.Infinite)
        except Exception:  # pragma: no cover - depends on host audio backend
            logger.warning(
                "Audio backend unavailable on this machine; running with audio disabled."
            )
            self._audio_available = False
            self._music_player = None
            self._music_output = None

    # -- configuration --------------------------------------------------
    def set_master_volume(self, volume: float) -> None:
        self._master_volume = max(0.0, min(1.0, volume))
        self._apply_volume()

    def set_muted(self, muted: bool) -> None:
        self._muted = muted
        self._apply_volume()

    def _effective_volume(self) -> float:
        return 0.0 if self._muted else self._master_volume

    def _apply_volume(self) -> None:
        if not self._audio_available:
            return
        vol = self._effective_volume()
        self._music_output.setVolume(vol)
        for effect in self._sfx_cache.values():
            effect.setVolume(vol)

    # -- sfx --------------------------------------------------------------
    def _get_effect(self, filename: str) -> Optional[QSoundEffect]:
        if not self._audio_available:
            return None
        if filename in self._sfx_cache:
            return self._sfx_cache[filename]

        full_path = os.path.join(self._audio_dir, filename)
        if not os.path.isfile(full_path):
            if filename not in self._warned_missing:
                logger.warning("SFX file missing, skipping playback: %s", full_path)
                self._warned_missing.add(filename)
            return None

        try:
            effect = QSoundEffect(self)
            effect.setSource(QUrl.fromLocalFile(full_path))
            effect.setVolume(self._effective_volume())
        except Exception:  # pragma: no cover - depends on host audio backend
            logger.warning("Failed to create sound effect for %s; disabling audio.", filename)
            self._audio_available = False
            return None
        self._sfx_cache[filename] = effect
        return effect

    def play_sfx(self, filename: str) -> None:
        effect = self._get_effect(filename)
        if effect is not None:
            effect.play()

    # -- music --------------------------------------------------------------
    def play_music(self, filename: str) -> None:
        if not self._audio_available:
            return
        full_path = os.path.join(self._audio_dir, filename)
        if not os.path.isfile(full_path):
            if filename not in self._warned_missing:
                logger.warning("Music file missing, skipping playback: %s", full_path)
                self._warned_missing.add(filename)
            return
        try:
            self._music_player.setSource(QUrl.fromLocalFile(full_path))
            self._music_output.setVolume(self._effective_volume())
            self._music_player.play()
        except Exception:  # pragma: no cover - depends on host audio backend
            logger.warning("Failed to play music %s; disabling audio.", filename)
            self._audio_available = False

    def stop_music(self) -> None:
        if not self._audio_available:
            return
        self._music_player.stop()
