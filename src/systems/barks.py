"""
Barks system: auto-fire overhead text bubbles based on NPC traits.
"""
from __future__ import annotations

import random

from src.entities.avatar import Avatar, AvatarState, Bark
from src.utils.animations import spring_step
from constants import (
    BARK_COOLDOWN_MIN, BARK_COOLDOWN_MAX,
    EMOTE_DURATION, BARK_LINES,
    SPRING_STIFFNESS, SPRING_DAMPING,
)


def tick_barks(avatar: Avatar, dt: float) -> None:
    """Per-frame bark lifecycle update."""
    # 1. Tick cooldown
    if avatar.bark_cooldown > 0:
        avatar.bark_cooldown -= dt

    # 2. Update active bark
    if avatar.current_bark is not None:
        b = avatar.current_bark
        b.elapsed += dt

        # Float-up spring (spring_y → 0)
        b.spring_y, b.spring_vel = spring_step(
            b.spring_y, b.spring_vel,
            target=0.0,
            stiffness=180.0,
            damping=18.0,
            dt=dt,
        )

        if b.elapsed >= b.lifetime:
            avatar.current_bark = None

    # 3. Fire new bark when cooldown expires
    if (
        avatar.current_bark is None
        and avatar.bark_cooldown <= 0
        and avatar.state not in (AvatarState.INTERACTING,)
    ):
        avatar.current_bark = pick_bark(avatar)
        avatar.bark_cooldown = random.uniform(BARK_COOLDOWN_MIN, BARK_COOLDOWN_MAX)


def pick_bark(avatar: Avatar) -> Bark:
    """Select a bark line based on traits and vibe."""
    candidates: list[str] = []

    for trait in avatar.traits:
        lines = BARK_LINES.get(trait)
        if lines:
            candidates.extend(lines)

    if avatar.vibe < -0.5:
        candidates.extend(BARK_LINES.get("__low_vibe__", []))
    if avatar.vibe > 0.7:
        candidates.extend(BARK_LINES.get("__high_vibe__", []))

    if not candidates:
        candidates = ["...", "~"]

    text = random.choice(candidates)
    return Bark(text=text, lifetime=EMOTE_DURATION, spring_y=20.0, spring_vel=0.0)
