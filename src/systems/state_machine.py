"""
Finite State Machine for Avatar states.
Valid transitions:
    IDLE        → MOVING, INTERACTING
    MOVING      → IDLE, INTERACTING
    INTERACTING → EMOTING, IDLE
    EMOTING     → IDLE
"""
from __future__ import annotations

import random
import math

from src.entities.avatar import Avatar, AvatarState
from constants import (
    IDLE_DURATION_MIN, IDLE_DURATION_MAX,
    EMOTE_DURATION, BATTERY_DRAIN_RATE,
    AVATAR_RADIUS,
)

# Valid state transitions
_VALID_TRANSITIONS: dict[AvatarState, set] = {
    AvatarState.IDLE:        {AvatarState.MOVING, AvatarState.INTERACTING},
    AvatarState.MOVING:      {AvatarState.IDLE,   AvatarState.INTERACTING},
    AvatarState.INTERACTING: {AvatarState.EMOTING, AvatarState.IDLE},
    AvatarState.EMOTING:     {AvatarState.IDLE},
}


def transition(avatar: Avatar, new_state: AvatarState) -> bool:
    """
    Attempt a state transition. Returns True if successful.
    Resets state_timer and applies entry actions.
    """
    if new_state not in _VALID_TRANSITIONS.get(avatar.state, set()):
        return False

    avatar.state       = new_state
    avatar.state_timer = 0.0

    if new_state == AvatarState.INTERACTING:
        # Freeze in place while interacting
        avatar.target_x    = avatar.x
        avatar.target_y    = avatar.y
        avatar.target_locked = True

    elif new_state in (AvatarState.IDLE, AvatarState.EMOTING):
        avatar.target_locked = False

    return True


def update_state(
    avatar: Avatar,
    dt: float,
    world_w: int,
    world_h: int,
) -> None:
    """Autonomous per-frame state updates."""
    avatar.state_timer += dt

    if avatar.state == AvatarState.IDLE:
        if avatar.state_timer >= avatar.idle_duration:
            # Pick a new random destination
            if not avatar.target_locked:
                margin = AVATAR_RADIUS + 20
                avatar.target_x = random.uniform(margin, world_w - margin)
                avatar.target_y = random.uniform(margin, world_h - margin)
            transition(avatar, AvatarState.MOVING)
            avatar.idle_duration = random.uniform(IDLE_DURATION_MIN, IDLE_DURATION_MAX)

    elif avatar.state == AvatarState.MOVING:
        dist = math.hypot(avatar.x - avatar.target_x, avatar.y - avatar.target_y)
        if dist < 5.0:
            transition(avatar, AvatarState.IDLE)

    elif avatar.state == AvatarState.INTERACTING:
        # Drain social battery
        avatar.social_battery -= BATTERY_DRAIN_RATE * dt
        avatar.social_battery  = max(0.0, avatar.social_battery)
        if avatar.social_battery <= 0.0:
            # Exhausted — bail out
            transition(avatar, AvatarState.IDLE)
            avatar.interacting_with = None

    elif avatar.state == AvatarState.EMOTING:
        if avatar.state_timer >= EMOTE_DURATION:
            transition(avatar, AvatarState.IDLE)
