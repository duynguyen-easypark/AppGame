"""
Procedural avatar drawing using pygame primitives.
Each avatar has a shape (circle / rounded-square / diamond) and unique colors.
"""
from __future__ import annotations

import math
import random
import pygame

from constants import AVATAR_RADIUS, AVATAR_BODY_COLORS, AVATAR_ACCENT_COLORS


def generate_avatar_visuals(avatar_id: int) -> dict:
    """Deterministic visual assignment from avatar_id."""
    rng = random.Random(avatar_id * 1337 + 42)
    body_color   = AVATAR_BODY_COLORS[avatar_id % len(AVATAR_BODY_COLORS)]
    accent_color = AVATAR_ACCENT_COLORS[rng.randint(0, len(AVATAR_ACCENT_COLORS) - 1)]
    shape_index  = avatar_id % 3
    return {
        "body_color":   body_color,
        "accent_color": accent_color,
        "shape_index":  shape_index,
    }


def draw_avatar(
    surface: pygame.Surface,
    avatar,
    sway_offset: float = 0.0,
) -> None:
    """Draw the avatar at its current position with sway offset applied."""
    draw_pos = (int(avatar.x), int(avatar.y + sway_offset))

    if avatar.shape_index == 0:
        _draw_circle_avatar(surface, draw_pos, avatar.body_color, avatar.accent_color, avatar.vibe)
    elif avatar.shape_index == 1:
        _draw_square_avatar(surface, draw_pos, avatar.body_color, avatar.accent_color, avatar.vibe)
    else:
        _draw_diamond_avatar(surface, draw_pos, avatar.body_color, avatar.accent_color, avatar.vibe)


# ---------------------------------------------------------------------------
# Shape variants
# ---------------------------------------------------------------------------

def _draw_circle_avatar(
    surface: pygame.Surface,
    pos: tuple,
    body_color: tuple,
    accent_color: tuple,
    vibe: float,
) -> None:
    cx, cy = pos
    r = AVATAR_RADIUS

    # Body
    pygame.draw.circle(surface, body_color, (cx, cy), r)
    # Inner accent disc
    pygame.draw.circle(surface, accent_color, (cx, cy), r // 3)

    _draw_face(surface, cx, cy, r, vibe, accent_color)


def _draw_square_avatar(
    surface: pygame.Surface,
    pos: tuple,
    body_color: tuple,
    accent_color: tuple,
    vibe: float,
) -> None:
    cx, cy = pos
    r = AVATAR_RADIUS
    rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)

    pygame.draw.rect(surface, body_color, rect, border_radius=8)
    # Accent inner square
    inner = pygame.Rect(cx - r // 3, cy - r // 3, (r // 3) * 2, (r // 3) * 2)
    pygame.draw.rect(surface, accent_color, inner, border_radius=4)

    _draw_face(surface, cx, cy, r, vibe, accent_color)


def _draw_diamond_avatar(
    surface: pygame.Surface,
    pos: tuple,
    body_color: tuple,
    accent_color: tuple,
    vibe: float,
) -> None:
    cx, cy = pos
    r = AVATAR_RADIUS

    # Diamond = rotated square via polygon
    pts = [
        (cx,     cy - r),   # top
        (cx + r, cy),       # right
        (cx,     cy + r),   # bottom
        (cx - r, cy),       # left
    ]
    pygame.draw.polygon(surface, body_color, pts)
    # Small inner diamond
    hr = r // 3
    inner_pts = [
        (cx,      cy - hr),
        (cx + hr, cy),
        (cx,      cy + hr),
        (cx - hr, cy),
    ]
    pygame.draw.polygon(surface, accent_color, inner_pts)

    _draw_face(surface, cx, cy, r, vibe, accent_color)


# ---------------------------------------------------------------------------
# Shared face drawing
# ---------------------------------------------------------------------------

def _draw_face(
    surface: pygame.Surface,
    cx: int,
    cy: int,
    r: int,
    vibe: float,
    accent_color: tuple,
) -> None:
    """Draw eyes and a vibe-dependent mouth."""
    eye_r    = max(2, r // 7)
    eye_off  = r // 3
    eye_y    = cy - r // 5

    # Eyes
    left_eye  = (cx - eye_off, eye_y)
    right_eye = (cx + eye_off, eye_y)

    # White of eye
    pygame.draw.circle(surface, (255, 255, 255), left_eye,  eye_r + 1)
    pygame.draw.circle(surface, (255, 255, 255), right_eye, eye_r + 1)
    # Pupil
    pupil_color = (30, 30, 50) if _is_light(accent_color) else (220, 220, 220)
    pygame.draw.circle(surface, pupil_color, left_eye,  eye_r)
    pygame.draw.circle(surface, pupil_color, right_eye, eye_r)

    # Mouth — arc; vibe determines smile/frown
    mouth_rect_w = r
    mouth_rect_h = r // 2
    mouth_cx     = cx - mouth_rect_w // 2
    mouth_y_base = cy + r // 5

    if vibe >= 0:
        # Smile: arc from π to 2π (bottom of ellipse)
        mouth_y  = mouth_y_base - mouth_rect_h // 4
        arc_rect = pygame.Rect(mouth_cx, mouth_y, mouth_rect_w, mouth_rect_h)
        pygame.draw.arc(surface, (30, 30, 50), arc_rect, math.pi, 2 * math.pi, 2)
    else:
        # Frown: arc from 0 to π (top of ellipse), shifted down
        mouth_y  = mouth_y_base
        arc_rect = pygame.Rect(mouth_cx, mouth_y, mouth_rect_w, mouth_rect_h)
        pygame.draw.arc(surface, (30, 30, 50), arc_rect, 0, math.pi, 2)


def _is_light(color: tuple) -> bool:
    """Return True if color luminance is above threshold (determines pupil shade)."""
    r, g, b = color[:3]
    return (0.299 * r + 0.587 * g + 0.114 * b) > 128
