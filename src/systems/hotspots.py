"""
Hotspot system: detect avatars inside zones, charge social battery, sync sway.
"""
from __future__ import annotations

import math
from typing import List

from src.entities.avatar import Avatar
from constants import HOTSPOT_CHARGE_RATE

# Shared sway phase for synchronized animations when in hotspot
_global_sway_phase: float = 0.0
_SWAY_SPEED = 2.2   # radians per second


def update_hotspots(avatars: List[Avatar], hotspots: List[dict], dt: float) -> None:
    global _global_sway_phase
    _global_sway_phase += _SWAY_SPEED * dt

    for avatar in avatars:
        inside = None
        for hs in hotspots:
            hx, hy = hs["pos"]
            dist = math.hypot(avatar.x - hx, avatar.y - hy)
            if dist <= hs["radius"]:
                inside = hs["id"]
                break

        avatar.in_hotspot = inside

        if inside is not None:
            avatar.social_battery = min(1.0, avatar.social_battery + HOTSPOT_CHARGE_RATE * dt)
            # Sync sway phase to global
            avatar.sway_phase = _global_sway_phase
        else:
            # Independent idle sway
            avatar.sway_phase += dt * (0.9 + abs(avatar.vibe) * 0.4)


def get_hotspot_sway_offset(avatar: Avatar) -> float:
    """Y pixel offset for sway animation."""
    amplitude = 5.0 if avatar.in_hotspot else 1.5
    return math.sin(avatar.sway_phase) * amplitude
