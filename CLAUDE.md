# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Pulse Space** — a lightweight 2D social simulator built with Python and pygame. Browser-independent; runs as a native desktop window. NPCs roam, interact, bark dialogue, and gather at hotspots.

## Commands

```bash
pip install -r requirements.txt   # Install pygame>=2.2.0
python main.py                    # Run the game
```

## Architecture

The game follows a **simplified ECS** pattern with a clear data/logic/render separation:

- **Data layer** (`src/entities/avatar.py`) — `Avatar` and `Bark` dataclasses; no pygame imports; no rendering
- **Systems** (`src/systems/`) — stateless functions that mutate `Avatar` fields
- **Renderers** (`src/components/`) — read entity state, draw to pygame Surfaces; own no game state
- **Game loop** (`main.py`) — owns all mutable state, wires systems together, calls `pygame.display.flip()`

### Avatar State Machine
`IDLE → MOVING → INTERACTING → EMOTING` (transitions in `src/systems/state_machine.py`)

`vibe` score (`-1.0 to 1.0`) drives speed, bark content, mouth shape, and dialogue tone.

### System Update Order (must be preserved)
```
update_state → lerp_move → apply_separation → clamp_to_world
→ update_hotspots → update_proximity → tick_barks → render
```
`apply_separation` **must** run after `lerp_move` to avoid jitter.

### Key Systems

| System | File | Purpose |
|---|---|---|
| State Machine | `systems/state_machine.py` | FSM transitions, idle timers, battery drain |
| Movement | `systems/movement.py` | Exponential lerp + O(n²) soft separation |
| Proximity | `systems/proximity.py` | Radial trigger → `on_interact` callback, spring-animate `proximity_scale` |
| Hotspots | `systems/hotspots.py` | Firepit/Jukebox zones — charge battery, sync `sway_phase` globally |
| Barks | `systems/barks.py` | Auto-fire overhead text from traits, spring float-up animation |
| Mock LLM | `services/mock_llm.py` | Template dialogue: `[Greeting]+[Trait Comment]+[Action Hook]` |
| Avatar Gen | `utils/avatar_generator.py` | Procedural circle/square/diamond shapes + face drawn with pygame primitives |

### Spring Animation
`utils/animations.py:spring_step()` uses **semi-implicit Euler** (velocity updated before position). This is critical — explicit Euler will explode at `SPRING_STIFFNESS=300`. Always update velocity first.

### HiDPI / Window Resize
`pygame.RESIZABLE | pygame.SCALED` — game renders at fixed `1280×720` logical resolution; pygame handles physical scaling automatically. No `devicePixelRatio` math needed.

### Sub-surface Split
World and panel are `screen.subsurface()` slices — zero-copy, automatically clipped. No bounds checks needed in renderers.

## Tuning Constants (`constants.py`)
All game feel values live here: `SPRING_STIFFNESS`, `SPRING_DAMPING`, `LERP_FACTOR`, `INTERACTION_RADIUS`, `BASE_SPEED`, personality dicts, bark lines, hotspot positions.
