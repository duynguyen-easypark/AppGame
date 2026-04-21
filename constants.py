# --- Display ---
WINDOW_WIDTH   = 1280
WINDOW_HEIGHT  = 720
PANEL_WIDTH    = 260
WORLD_WIDTH    = WINDOW_WIDTH - PANEL_WIDTH   # 1020
WORLD_HEIGHT   = WINDOW_HEIGHT
FPS            = 60
BACKGROUND_COLOR = (18, 18, 30)
PANEL_COLOR      = (12, 12, 24)

# --- Avatar ---
AVATAR_RADIUS         = 22
NPC_COUNT             = 8
IDLE_DURATION_MIN     = 3.0
IDLE_DURATION_MAX     = 8.0
INTERACTION_RADIUS    = 90
EMOTE_DURATION        = 2.5   # seconds a bark/emote stays visible
BARK_COOLDOWN_MIN     = 6.0
BARK_COOLDOWN_MAX     = 16.0
INTERACTION_LIFETIME  = 4.0   # seconds an interaction lasts

# --- Movement ---
BASE_SPEED         = 70.0    # pixels/second at vibe=0
VIBE_SPEED_SCALE   = 45.0    # speed += vibe * VIBE_SPEED_SCALE
LERP_FACTOR        = 5.5     # exponential lerp coefficient per second
SEPARATION_RADIUS  = AVATAR_RADIUS * 2.6
SEPARATION_FORCE   = 130.0

# --- Social Battery ---
BATTERY_DRAIN_RATE   = 0.018   # per second while INTERACTING
HOTSPOT_CHARGE_RATE  = 0.04    # per second while inside hotspot

# --- Spring Animation ---
SPRING_STIFFNESS  = 300.0   # k
SPRING_DAMPING    = 22.0    # c — underdamped for a subtle pop

# --- Personalities ---
PERSONALITIES = {
    "Bubbly": {
        "vibe": 0.9,
        "traits": ["loves dancing", "tells jokes", "hugs everyone"],
    },
    "Chill": {
        "vibe": 0.3,
        "traits": ["vibes quietly", "nods along", "finds the snacks"],
    },
    "Anxious": {
        "vibe": -0.4,
        "traits": ["checks phone", "overthinks", "apologises constantly"],
    },
    "Brooding": {
        "vibe": -0.8,
        "traits": ["stares into distance", "writes poetry", "sighs deeply"],
    },
    "Curious": {
        "vibe": 0.6,
        "traits": ["asks questions", "pokes things", "reads everything"],
    },
    "Sarcastic": {
        "vibe": 0.1,
        "traits": ["eye-rolls", "makes quips", "secretly helpful"],
    },
}

NPC_NAMES = [
    "Zara", "Finn", "Milo", "Lyra", "Cass", "Rex", "Nova", "Eli",
    "Pax", "Wren", "Juno", "Theo", "Iris", "Dax", "Aya", "Bex",
]

# --- Bark templates keyed by trait ---
BARK_LINES = {
    "loves dancing":        ["*wiggles*", "Feel that beat!", "Dance with me!", "BPM go brr"],
    "tells jokes":          ["Why did the NPC cross the map?", "*ba dum tss*", "Get it? ...No?"],
    "hugs everyone":        ["Come here!", "*squish*", "Group hug??"],
    "vibes quietly":        ["mmm.", "this is nice.", "...chillin."],
    "nods along":           ["yeah.", "totally.", "*nods*"],
    "finds the snacks":     ["Anyone seen the snacks?", "I smell food.", "10/10 vibes here."],
    "checks phone":         ["...no signal.", "One sec.", "Did I get a notif?", "brb"],
    "overthinks":           ["Wait, what did they mean by that?", "Is this fine?", "Hmm."],
    "apologises constantly": ["Sorry!", "Oh! My bad.", "Was that me? Sorry."],
    "stares into distance": ["...", "The void stares back.", "Hmm.", "...deep thoughts."],
    "writes poetry":        ["'Stars above, pixels below...'", "*scribbles*", "Moody hours."],
    "sighs deeply":         ["*sigh*", "What is even the point.", "Ugh."],
    "asks questions":       ["But why though?", "Interesting...", "How does that work?", "Hm?"],
    "pokes things":         ["*poke*", "What's this do?", "Interesting texture."],
    "reads everything":     ["Did you read the sign?", "According to this...", "Fascinating."],
    "eye-rolls":            ["Sure, Jan.", "Obviously.", "*sigh*", "Right."],
    "makes quips":          ["Bold of you to assume.", "Classic.", "Noted."],
    "secretly helpful":     ["Here, let me...", "Actually, try this.", "You're welcome."],
    # fallback for low-vibe avatars
    "__low_vibe__":         ["...", "~", "whatever.", "...k."],
    "__high_vibe__":        ["YESSS!", "LET'S GO!", "*vibrates*", "WOO!"],
}

# --- Hotspot definitions ---
HOTSPOTS = [
    {
        "id": "firepit",
        "label": "Firepit",
        "pos": (300, 430),
        "radius": 72,
        "color": (255, 120, 40),
        "glow": (255, 60, 10),
        "effect": "sway",
        "icon": "🔥",
    },
    {
        "id": "jukebox",
        "label": "Jukebox",
        "pos": (720, 200),
        "radius": 62,
        "color": (80, 200, 255),
        "glow": (20, 120, 220),
        "effect": "bounce",
        "icon": "🎵",
    },
]

# --- Procedural avatar colors ---
AVATAR_BODY_COLORS = [
    (255,  90,  90),   # coral
    ( 90, 190, 255),   # sky blue
    (110, 255, 145),   # mint
    (255, 215,  70),   # yellow
    (195,  90, 255),   # purple
    (255, 155,  50),   # orange
    ( 70, 240, 215),   # teal
    (255,  90, 175),   # pink
]
AVATAR_ACCENT_COLORS = [
    (255, 255, 255),
    ( 20,  20,  30),
    (255, 235, 100),
    (170,  90, 255),
]

# --- Social Log ---
LOG_MAX_ENTRIES  = 40
LOG_FONT_SIZE    = 13
LOG_LINE_HEIGHT  = 17
