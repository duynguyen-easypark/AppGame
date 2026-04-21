from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional

from constants import (
    PERSONALITIES, NPC_NAMES,
    AVATAR_BODY_COLORS, AVATAR_ACCENT_COLORS,
    BARK_COOLDOWN_MIN, BARK_COOLDOWN_MAX,
    IDLE_DURATION_MIN, IDLE_DURATION_MAX,
    AVATAR_RADIUS,
)


class AvatarState(Enum):
    IDLE        = auto()
    MOVING      = auto()
    INTERACTING = auto()
    EMOTING     = auto()


@dataclass
class Bark:
    text:      str
    elapsed:   float = 0.0
    lifetime:  float = 2.5
    spring_y:  float = 20.0   # starts below rest position, springs to 0
    spring_vel: float = 0.0


@dataclass
class Avatar:
    id:           int
    name:         str
    personality:  str          # key into PERSONALITIES
    traits:       list

    vibe:         float        # -1.0 to 1.0
    body_color:   tuple
    accent_color: tuple
    shape_index:  int          # 0=circle, 1=rounded-square, 2=diamond

    x:            float
    y:            float
    target_x:     float
    target_y:     float

    state:        AvatarState = AvatarState.IDLE
    state_timer:  float = 0.0
    idle_duration: float = 5.0

    social_battery:    float = 1.0
    interacting_with:  Optional[int] = None
    interaction_timer: float = 0.0

    current_bark:  Optional[Bark] = None
    bark_cooldown: float = 0.0

    in_hotspot:    Optional[str] = None
    sway_phase:    float = 0.0

    proximity_scale: float = 0.0   # spring-animated scale for interaction bubble
    proximity_vel:   float = 0.0

    is_player: bool = False

    # Lock target so state machine won't override it mid-interaction
    target_locked: bool = False


def make_npc(avatar_id: int, world_w: int, world_h: int) -> Avatar:
    rng = random.Random(avatar_id * 1337 + 7)

    personality_name = rng.choice(list(PERSONALITIES.keys()))
    p = PERSONALITIES[personality_name]

    body_color   = AVATAR_BODY_COLORS[avatar_id % len(AVATAR_BODY_COLORS)]
    accent_color = AVATAR_ACCENT_COLORS[avatar_id % len(AVATAR_ACCENT_COLORS)]
    shape_index  = avatar_id % 3

    margin = AVATAR_RADIUS + 20
    x = rng.uniform(margin, world_w - margin)
    y = rng.uniform(margin, world_h - margin)

    name = NPC_NAMES[avatar_id % len(NPC_NAMES)]

    return Avatar(
        id=avatar_id,
        name=name,
        personality=personality_name,
        traits=list(p["traits"]),
        vibe=p["vibe"],
        body_color=body_color,
        accent_color=accent_color,
        shape_index=shape_index,
        x=x,
        y=y,
        target_x=x,
        target_y=y,
        idle_duration=rng.uniform(IDLE_DURATION_MIN, IDLE_DURATION_MAX),
        bark_cooldown=rng.uniform(2.0, BARK_COOLDOWN_MAX),
    )
