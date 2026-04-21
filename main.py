"""
Pulse Space — main entry point.
Run:            python main.py
Web build:      python -m pygbag --build main.py  → build/web/
"""
from __future__ import annotations

import asyncio
import sys
import pygame

from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, PANEL_WIDTH, WORLD_WIDTH, WORLD_HEIGHT,
    FPS, HOTSPOTS, NPC_COUNT, INTERACTION_LIFETIME,
)
from src.entities.avatar import Avatar, AvatarState, make_npc
from src.systems.state_machine import transition, update_state
from src.systems.movement import lerp_move, apply_separation, clamp_to_world
from src.systems.proximity import update_proximity
from src.systems.hotspots import update_hotspots
from src.systems.barks import tick_barks
from src.components.game_canvas import GameCanvas
from src.components.social_log import SocialLog
from src.services.mock_llm import generate_dialogue, vibe_bracket


def _vibe_color(vibe: float) -> tuple:
    bracket = vibe_bracket(vibe)
    if bracket == "high_vibe":
        return (110, 240, 140)
    if bracket == "low_vibe":
        return (200, 100, 110)
    return (190, 190, 210)


def _find(avatars: list, target_id: int) -> Avatar | None:
    for a in avatars:
        if a.id == target_id:
            return a
    return None


async def main() -> None:
    pygame.init()
    pygame.font.init()
    pygame.display.set_caption("Pulse Space")

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))

    # Sub-surfaces share screen's pixel buffer (zero-copy)
    world_surf = screen.subsurface(pygame.Rect(0, 0, WORLD_WIDTH, WINDOW_HEIGHT))
    panel_surf = screen.subsurface(pygame.Rect(WORLD_WIDTH, 0, PANEL_WIDTH, WINDOW_HEIGHT))

    clock   = pygame.time.Clock()
    canvas  = GameCanvas(world_surf)
    log     = SocialLog(panel_surf)
    avatars = [make_npc(i, WORLD_WIDTH, WORLD_HEIGHT) for i in range(NPC_COUNT)]

    # active_interactions: { avatar_id: (partner_id, speaker_line, listener_line, timer) }
    active_interactions: dict = {}
    game_time = 0.0

    # Track which pairs have recently interacted to prevent immediate re-trigger
    recently_interacted: set = set()
    interaction_cooldown = INTERACTION_LIFETIME + 2.0

    def on_interact(a: Avatar, b: Avatar) -> None:
        pair_key = (min(a.id, b.id), max(a.id, b.id))
        if pair_key in recently_interacted:
            return
        if a.id in active_interactions or b.id in active_interactions:
            return

        recently_interacted.add(pair_key)

        transition(a, AvatarState.INTERACTING)
        transition(b, AvatarState.INTERACTING)
        a.interacting_with = b.id
        b.interacting_with = a.id

        speaker_line, listener_line = generate_dialogue(a, b)
        active_interactions[a.id] = (b.id, speaker_line, listener_line, 0.0)

        log.add_entry(f"{a.name} → {b.name}: {speaker_line}", _vibe_color(a.vibe))
        log.add_entry(f"  {b.name}: {listener_line}", _vibe_color(b.vibe))

    # Timer to decay recently_interacted pairs
    pair_timers: dict = {}

    while True:
        # --- Events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                if mx < WORLD_WIDTH:
                    # Move first non-interacting avatar (or create a player if desired)
                    player = next((a for a in avatars if a.is_player), None)
                    if player and player.state not in (AvatarState.INTERACTING,):
                        player.target_x = float(mx)
                        player.target_y = float(my)
                        player.target_locked = False
                        transition(player, AvatarState.MOVING)

        # --- Delta time (capped to avoid spiral-of-death on lag spikes) ---
        raw_dt  = clock.tick(FPS)
        dt      = min(raw_dt / 1000.0, 0.05)
        game_time += dt

        # --- Decay recently-interacted pairs ---
        for key in list(pair_timers):
            pair_timers[key] += dt
            if pair_timers[key] >= interaction_cooldown:
                recently_interacted.discard(key)
                del pair_timers[key]
        for key in recently_interacted - set(pair_timers):
            pair_timers[key] = 0.0

        # ================================================================
        # Update systems (ORDER MATTERS — see CLAUDE.md)
        # ================================================================

        # 1. State machine (autonomous transitions)
        for avatar in avatars:
            update_state(avatar, dt, WORLD_WIDTH, WORLD_HEIGHT)

        # 2. Lerp movement
        for avatar in avatars:
            lerp_move(avatar, dt)

        # 3. Soft separation (after lerp to avoid jitter)
        apply_separation(avatars, dt)

        # 4. Clamp to world bounds
        for avatar in avatars:
            clamp_to_world(avatar, WORLD_WIDTH, WORLD_HEIGHT)

        # 5. Hotspot effects (battery, sway sync)
        update_hotspots(avatars, HOTSPOTS, dt)

        # 6. Proximity / interaction triggers
        update_proximity(avatars, dt, on_interact)

        # 7. Barks
        for avatar in avatars:
            tick_barks(avatar, dt)

        # 8. Tick active interactions; expire and release avatar pairs
        expired = []
        for aid, (bid, sp, lp, timer) in active_interactions.items():
            new_timer = timer + dt
            if new_timer >= INTERACTION_LIFETIME:
                expired.append(aid)
            else:
                active_interactions[aid] = (bid, sp, lp, new_timer)

        for aid in expired:
            data = active_interactions.pop(aid, None)
            if data is None:
                continue
            bid = data[0]
            a   = _find(avatars, aid)
            b   = _find(avatars, bid)
            if a:
                a.interacting_with = None
                transition(a, AvatarState.IDLE)
            if b:
                b.interacting_with = None
                transition(b, AvatarState.IDLE)

        # ================================================================
        # Render
        # ================================================================
        canvas.render(avatars, HOTSPOTS, active_interactions, game_time)
        log.render(game_time)
        pygame.display.flip()

        # Yield control back to browser each frame (required for pygbag/WASM)
        await asyncio.sleep(0)


asyncio.run(main())
