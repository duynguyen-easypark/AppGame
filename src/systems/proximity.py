"""
Proximity system: detect avatar pairs within interaction range,
trigger interactions, and spring-animate proximity_scale on avatars.
"""
from __future__ import annotations

import math
from typing import List, Callable, Optional, Tuple

from src.entities.avatar import Avatar, AvatarState
from src.utils.animations import spring_step
from constants import INTERACTION_RADIUS, SPRING_STIFFNESS, SPRING_DAMPING


def update_proximity(
    avatars: List[Avatar],
    dt: float,
    on_interact: Callable,
) -> None:
    """
    Per-frame proximity pass:
    1. Find free pairs within INTERACTION_RADIUS and call on_interact.
    2. Break stale interactions where partners drifted too far.
    3. Spring-update proximity_scale for all avatars.
    """
    # --- Find new interaction pairs ---
    free = [a for a in avatars
            if a.state not in (AvatarState.INTERACTING, AvatarState.EMOTING)]

    checked = set()
    for i, a in enumerate(free):
        for b in free[i + 1:]:
            key = (min(a.id, b.id), max(a.id, b.id))
            if key in checked:
                continue
            checked.add(key)

            dist = math.hypot(a.x - b.x, a.y - b.y)
            if dist <= INTERACTION_RADIUS:
                on_interact(a, b)

    # --- Break broken interactions ---
    interacting = [a for a in avatars if a.state == AvatarState.INTERACTING]
    for a in interacting:
        if a.interacting_with is None:
            continue
        partner = _find_avatar(avatars, a.interacting_with)
        if partner is None:
            continue
        dist = math.hypot(a.x - b.x, a.y - b.y) if (b := partner) else 999
        if dist > INTERACTION_RADIUS * 1.8:
            from src.systems.state_machine import transition
            transition(a, AvatarState.IDLE)
            a.interacting_with = None

    # --- Spring-update proximity_scale ---
    interacting_ids = {a.id for a in avatars if a.state == AvatarState.INTERACTING}
    for avatar in avatars:
        target = 1.0 if avatar.id in interacting_ids else 0.0
        avatar.proximity_scale, avatar.proximity_vel = spring_step(
            avatar.proximity_scale,
            avatar.proximity_vel,
            target,
            stiffness=SPRING_STIFFNESS,
            damping=SPRING_DAMPING,
            dt=dt,
        )
        # Clamp to allow slight overshoot for pop effect
        avatar.proximity_scale = max(0.0, min(1.25, avatar.proximity_scale))


def _find_avatar(avatars: List[Avatar], avatar_id: int) -> Optional[Avatar]:
    for a in avatars:
        if a.id == avatar_id:
            return a
    return None
