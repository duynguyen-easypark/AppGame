"""
Movement system: lerp toward target + soft separation + world clamping.
"""
from __future__ import annotations

import math
from typing import List

from src.entities.avatar import Avatar, AvatarState
from constants import (
    BASE_SPEED, VIBE_SPEED_SCALE,
    LERP_FACTOR,
    SEPARATION_RADIUS, SEPARATION_FORCE,
    AVATAR_RADIUS,
)


def compute_speed(avatar: Avatar) -> float:
    speed = BASE_SPEED + avatar.vibe * VIBE_SPEED_SCALE
    return max(20.0, min(130.0, speed))


def lerp_move(avatar: Avatar, dt: float) -> None:
    """
    Exponential lerp: pos += (target - pos) * LERP_FACTOR * dt
    Only applied while MOVING (or when target_locked for in-place drift correction).
    Also increments sway_phase for animation.
    """
    if avatar.state not in (AvatarState.MOVING,):
        # Still do a tiny pull to prevent jitter from separation nudges
        avatar.sway_phase += dt * (0.8 + abs(avatar.vibe) * 0.5)
        return

    dx = avatar.target_x - avatar.x
    dy = avatar.target_y - avatar.y
    dist = math.hypot(dx, dy)

    if dist < 1.0:
        avatar.state_timer += 0.0  # handled by state machine
        return

    speed = compute_speed(avatar)
    step  = min(speed * dt, dist)
    ratio = step / dist

    avatar.x += dx * ratio
    avatar.y += dy * ratio

    # Sway phase — faster for high-vibe avatars
    avatar.sway_phase += dt * (1.0 + avatar.vibe * 0.8)


def apply_separation(avatars: List[Avatar], dt: float) -> None:
    """
    O(n²) soft collision avoidance. For each overlapping pair, push apart.
    """
    n = len(avatars)
    for i in range(n):
        for j in range(i + 1, n):
            a = avatars[i]
            b = avatars[j]
            dx = a.x - b.x
            dy = a.y - b.y
            dist = math.hypot(dx, dy) or 0.001

            if dist >= SEPARATION_RADIUS:
                continue

            overlap = 1.0 - dist / SEPARATION_RADIUS
            force   = SEPARATION_FORCE * overlap * dt
            nx, ny  = dx / dist, dy / dist

            # Interacting avatars resist being pushed apart (they're standing together)
            push_scale = 0.3 if (a.state == AvatarState.INTERACTING or
                                  b.state == AvatarState.INTERACTING) else 1.0

            a.x += nx * force * push_scale
            a.y += ny * force * push_scale
            b.x -= nx * force * push_scale
            b.y -= ny * force * push_scale


def clamp_to_world(avatar: Avatar, world_w: int, world_h: int) -> None:
    margin = AVATAR_RADIUS + 4
    avatar.x = max(float(margin), min(float(world_w - margin), avatar.x))
    avatar.y = max(float(margin), min(float(world_h - margin), avatar.y))
