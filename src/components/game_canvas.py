"""
Game canvas renderer.
Reads entity state and draws to the world sub-surface each frame.
All fonts are created once in __init__ — never inside render().
"""
from __future__ import annotations

import math
from typing import List, Dict

import pygame

from src.entities.avatar import Avatar, AvatarState
from src.systems.hotspots import get_hotspot_sway_offset
from src.utils.avatar_generator import draw_avatar
from src.utils.animations import (
    draw_bark_bubble,
    draw_interaction_bubble,
    draw_vibe_particles,
)
from constants import (
    WORLD_WIDTH, WORLD_HEIGHT,
    BACKGROUND_COLOR, AVATAR_RADIUS,
    INTERACTION_RADIUS, INTERACTION_LIFETIME,
)

# State indicator colours
_STATE_COLORS = {
    AvatarState.IDLE:        (100, 100, 140),
    AvatarState.MOVING:      ( 80, 200, 120),
    AvatarState.INTERACTING: (255, 200,  50),
    AvatarState.EMOTING:     (200,  80, 255),
}


class GameCanvas:
    def __init__(self, surface: pygame.Surface) -> None:
        self.surface   = surface
        self.font_sm   = pygame.font.SysFont("segoeui", 12)
        self.font_md   = pygame.font.SysFont("segoeui", 14, bold=True)
        self.font_bark = pygame.font.SysFont("segoeui", 13)

        # Pre-bake hotspot glow surfaces (one per hotspot; recreated on first render)
        self._glow_cache: Dict[str, pygame.Surface] = {}

    # ------------------------------------------------------------------
    # Main render entry
    # ------------------------------------------------------------------

    def render(
        self,
        avatars: List[Avatar],
        hotspots: List[dict],
        active_interactions: dict,
        game_time: float,
    ) -> None:
        surf = self.surface
        surf.fill(BACKGROUND_COLOR)

        # 1. Hotspot zones
        for hs in hotspots:
            self._draw_hotspot(hs)

        # 2. Proximity rings (faint, show interaction radius while interacting)
        for avatar in avatars:
            if avatar.state == AvatarState.INTERACTING and avatar.proximity_scale > 0.05:
                self._draw_proximity_ring(avatar)

        # 3. Avatars (back to front by y, painter's algorithm)
        for avatar in sorted(avatars, key=lambda a: a.y):
            sway = get_hotspot_sway_offset(avatar)
            draw_avatar(surf, avatar, sway)
            self._draw_state_dot(avatar, sway)
            self._draw_battery_bar(avatar, sway)
            # Name label
            self._draw_name(avatar, sway)

        # 4. Vibe particles / thought bubbles
        for avatar in avatars:
            sway = get_hotspot_sway_offset(avatar)
            draw_vibe_particles(surf, avatar, game_time, self.font_sm)

        # 5. Bark bubbles
        for avatar in avatars:
            if avatar.current_bark:
                draw_bark_bubble(surf, avatar, self.font_bark)

        # 6. Interaction dialogue bubbles
        for aid, (bid, sp, lp, timer) in active_interactions.items():
            a = _find(avatars, aid)
            b = _find(avatars, bid)
            if a and b and a.proximity_scale > 0.02:
                draw_interaction_bubble(
                    surf, a, b, sp, lp, timer, INTERACTION_LIFETIME, self.font_bark
                )

    # ------------------------------------------------------------------
    # Private draw helpers
    # ------------------------------------------------------------------

    def _draw_hotspot(self, hs: dict) -> None:
        hid   = hs["id"]
        hx, hy = hs["pos"]
        r     = hs["radius"]
        color = hs["color"]

        # Cache a glow surface per hotspot
        if hid not in self._glow_cache:
            size = r * 2 + 4
            s    = pygame.Surface((size, size), pygame.SRCALPHA)
            # Filled soft circle with alpha
            pygame.draw.circle(s, (*color, 45), (size // 2, size // 2), r)
            pygame.draw.circle(s, (*color, 80), (size // 2, size // 2), r, width=2)
            self._glow_cache[hid] = s

        glow = self._glow_cache[hid]
        self.surface.blit(glow, (hx - glow.get_width() // 2, hy - glow.get_height() // 2))

        # Label
        label = self.font_sm.render(hs["label"], True, color)
        self.surface.blit(label, (hx - label.get_width() // 2, hy + r + 4))

    def _draw_proximity_ring(self, avatar: Avatar) -> None:
        alpha = int(60 * avatar.proximity_scale)
        if alpha < 3:
            return
        s = pygame.Surface((INTERACTION_RADIUS * 2 + 4, INTERACTION_RADIUS * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(
            s,
            (255, 200, 50, alpha),
            (INTERACTION_RADIUS + 2, INTERACTION_RADIUS + 2),
            INTERACTION_RADIUS,
            width=1,
        )
        self.surface.blit(
            s,
            (int(avatar.x) - INTERACTION_RADIUS - 2, int(avatar.y) - INTERACTION_RADIUS - 2),
        )

    def _draw_state_dot(self, avatar: Avatar, sway: float) -> None:
        color = _STATE_COLORS.get(avatar.state, (100, 100, 100))
        cx = int(avatar.x) + AVATAR_RADIUS - 4
        cy = int(avatar.y + sway) - AVATAR_RADIUS + 4
        pygame.draw.circle(self.surface, (10, 10, 20), (cx, cy), 5)
        pygame.draw.circle(self.surface, color,        (cx, cy), 4)

    def _draw_battery_bar(self, avatar: Avatar, sway: float) -> None:
        bw   = AVATAR_RADIUS * 2
        bh   = 4
        bx   = int(avatar.x) - AVATAR_RADIUS
        by   = int(avatar.y + sway) + AVATAR_RADIUS + 5

        # Background
        pygame.draw.rect(self.surface, (30, 30, 50), (bx, by, bw, bh), border_radius=2)

        # Fill
        fill_w = int(bw * max(0.0, avatar.social_battery))
        if fill_w > 0:
            pct = avatar.social_battery
            if pct > 0.6:
                bar_color = (70, 220, 100)
            elif pct > 0.3:
                bar_color = (230, 200, 50)
            else:
                bar_color = (220, 70, 70)
            pygame.draw.rect(self.surface, bar_color, (bx, by, fill_w, bh), border_radius=2)

    def _draw_name(self, avatar: Avatar, sway: float) -> None:
        label = self.font_sm.render(avatar.name, True, (180, 180, 210))
        lx = int(avatar.x) - label.get_width() // 2
        ly = int(avatar.y + sway) + AVATAR_RADIUS + 11
        self.surface.blit(label, (lx, ly))


def _find(avatars: List[Avatar], target_id: int):
    for a in avatars:
        if a.id == target_id:
            return a
    return None
