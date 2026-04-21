"""
Spring animation helpers and bubble drawing utilities.
"""
from __future__ import annotations

import math
import pygame
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.entities.avatar import Avatar, Bark

from constants import SPRING_STIFFNESS, SPRING_DAMPING, AVATAR_RADIUS


# ---------------------------------------------------------------------------
# Core spring integrator (semi-implicit Euler — stable for game use)
# ---------------------------------------------------------------------------

def spring_step(
    value: float,
    velocity: float,
    target: float,
    stiffness: float = SPRING_STIFFNESS,
    damping: float   = SPRING_DAMPING,
    dt: float        = 0.0167,
) -> tuple[float, float]:
    """
    Returns (new_value, new_velocity).
    IMPORTANT: Update velocity FIRST (semi-implicit Euler) to stay stable.
    """
    force     = -stiffness * (value - target) - damping * velocity
    velocity += force * dt
    value    += velocity * dt
    return value, velocity


# ---------------------------------------------------------------------------
# Bark bubble drawing
# ---------------------------------------------------------------------------

def draw_bark_bubble(
    surface: pygame.Surface,
    avatar,
    font: pygame.font.Font,
) -> None:
    """Draw a speech bubble above the avatar with a float-up spring effect."""
    bark = avatar.current_bark
    if bark is None:
        return

    text   = bark.text
    pad_x, pad_y = 10, 6
    text_surf = font.render(text, True, (230, 230, 230))
    tw, th    = text_surf.get_size()
    bw, bh    = tw + pad_x * 2, th + pad_y * 2

    ax = int(avatar.x)
    ay = int(avatar.y + bark.spring_y)
    bx = ax - bw // 2
    by = ay - AVATAR_RADIUS - bh - 18   # above head

    # Fade-out in the last 30% of lifetime
    alpha = 255
    progress = bark.elapsed / bark.lifetime
    if progress > 0.70:
        alpha = int(255 * (1.0 - (progress - 0.70) / 0.30))
    alpha = max(0, min(255, alpha))

    # Draw on a temp surface so we can set alpha
    bubble = pygame.Surface((bw + 6, bh + 10), pygame.SRCALPHA)
    rect   = pygame.Rect(0, 0, bw, bh)

    bubble_color = (30, 30, 50, alpha)
    border_color = (120, 120, 180, alpha)

    pygame.draw.rect(bubble, bubble_color, rect, border_radius=8)
    pygame.draw.rect(bubble, border_color, rect, width=1, border_radius=8)

    # Triangle tail pointing down
    tail_x = bw // 2
    tail_pts = [(tail_x - 5, bh), (tail_x + 5, bh), (tail_x, bh + 8)]
    pygame.draw.polygon(bubble, bubble_color, tail_pts)
    pygame.draw.lines(bubble, border_color, False, [tail_pts[0], tail_pts[2], tail_pts[1]], 1)

    # Blit text onto bubble
    text_alpha_surf = font.render(text, True, (230, 230, 230))
    text_alpha_surf.set_alpha(alpha)
    bubble.blit(text_alpha_surf, (pad_x, pad_y))

    surface.blit(bubble, (bx, by))


# ---------------------------------------------------------------------------
# Interaction dialogue bubble drawing
# ---------------------------------------------------------------------------

def draw_interaction_bubble(
    surface: pygame.Surface,
    a,
    b,
    speaker_line: str,
    listener_line: str,
    timer: float,
    lifetime: float,
    font: pygame.font.Font,
) -> None:
    """Draw two dialogue bubbles between two interacting avatars."""
    mx = (a.x + b.x) / 2
    my = (a.y + b.y) / 2

    # Fade-out in last 0.6s
    alpha = 255
    remaining = lifetime - timer
    if remaining < 0.6:
        alpha = int(255 * (remaining / 0.6))
    alpha = max(0, min(255, alpha))

    scale = a.proximity_scale  # spring-animated scale

    _draw_single_dialogue(surface, speaker_line,  int(mx), int(my) - 30, scale, alpha, font)
    _draw_single_dialogue(surface, listener_line, int(mx), int(my) + 10, scale, alpha, font, flip=True)


def _draw_single_dialogue(
    surface: pygame.Surface,
    text: str,
    cx: int,
    cy: int,
    scale: float,
    alpha: int,
    font: pygame.font.Font,
    flip: bool = False,
) -> None:
    if scale < 0.02:
        return

    pad_x, pad_y = 10, 6
    text_surf = font.render(text, True, (230, 230, 230))
    tw, th    = text_surf.get_size()
    bw = int((tw + pad_x * 2) * scale)
    bh = int((th + pad_y * 2) * scale)
    if bw < 4 or bh < 4:
        return

    bx = cx - bw // 2
    by = cy - bh // 2

    bubble = pygame.Surface((bw, bh), pygame.SRCALPHA)
    rect   = pygame.Rect(0, 0, bw, bh)
    pygame.draw.rect(bubble, (25, 35, 60, alpha), rect, border_radius=6)
    pygame.draw.rect(bubble, (100, 140, 220, alpha), rect, width=1, border_radius=6)

    # Scale and blit text
    scaled_text = pygame.transform.smoothscale(
        text_surf,
        (int(tw * scale), int(th * scale)),
    )
    scaled_text.set_alpha(alpha)
    tx = (bw - scaled_text.get_width()) // 2
    ty = (bh - scaled_text.get_height()) // 2
    bubble.blit(scaled_text, (tx, ty))

    surface.blit(bubble, (bx, by))


# ---------------------------------------------------------------------------
# Vibe particles / thought bubbles
# ---------------------------------------------------------------------------

def draw_vibe_particles(
    surface: pygame.Surface,
    avatar,
    game_time: float,
    font: pygame.font.Font,
) -> None:
    """
    High vibe (>0.7): sparkle dots orbiting the avatar.
    Low vibe (<-0.6): render a "..." thought bubble.
    """
    if avatar.vibe > 0.7:
        count = 4
        radius_orbit = AVATAR_RADIUS + 10
        for i in range(count):
            angle = game_time * 2.5 + (i / count) * math.tau
            px = int(avatar.x + math.cos(angle) * radius_orbit)
            py = int(avatar.y + math.sin(angle) * radius_orbit)
            brightness = int(150 + 80 * math.sin(game_time * 4 + i))
            color = (min(255, brightness + 50), min(255, brightness), 50)
            pygame.draw.circle(surface, color, (px, py), 3)

    elif avatar.vibe < -0.6 and avatar.current_bark is None:
        # Soft "..." thought bubble
        text_surf = font.render("...", True, (140, 140, 160))
        text_surf.set_alpha(160)
        tx = int(avatar.x) - text_surf.get_width() // 2
        ty = int(avatar.y) - AVATAR_RADIUS - 20
        surface.blit(text_surf, (tx, ty))
