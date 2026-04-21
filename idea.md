# Role
Expert Game Architect and React Developer.

# Task
Build "Pulse Space," a high-fidelity, lightweight 2D social simulator. 

# Architectural Requirements
1.  **Entity-Component System (Simplified):** Separate 'Data' (Personalities/Stats) from 'View' (Canvas Rendering).
2.  **State Machine:** Use a Finite State Machine for Avatars (IDLE, MOVING, INTERACTING, EMOTING).
3.  **Proximity Logic:** Use a "Radial Trigger" system. When in range, use a "Spring Animation" to pop up the UI.

# Refined Feature Set
- **Dynamic Personalities:** Each entity has a `vibe` score (-1.0 to 1.0). 
    - High Vibe = Energetic animations, faster movement.
    - Low Vibe = Slow movement, "..." thought bubbles.
- **The "Barks" System:** NPCs occasionally fire overhead text bubbles automatically based on their traits without user input.
- **Interactive Objects:** Add "Hotspots" (e.g., a Firepit, a Jukebox). If avatars gather there, their 'Social Battery' increases, and animations sync up (e.g., everyone starts swaying).
- **Responsive Canvas:** Ensure the canvas scales to fit the window and handles high-DPI (Retina) displays.

# Technical Implementation Details
- **Movement:** Implement smooth A* pathfinding or simple linear interpolation (Lerp) with collision avoidance.
- **UI:** Create a "Social Log" on the right side that records past interactions.
- **Assets:** Use procedurally generated SVG avatars (mix and match colors/shapes) so every NPC looks unique.

# Output Strategy
1. Create a `constants.js` for game config (speeds, radii, personality types).
2. Build a `useGameEngine` hook to handle the `requestAnimationFrame` loop.
3. Build the `GameCanvas` component using the Canvas API for performance.
4. Integrate a "Mock LLM" service that uses structured templates: "[Greeting] + [Trait-based Comment] + [Action Hook]".