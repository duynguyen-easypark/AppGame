"""
Mock LLM service: template-based dialogue generator.
Structure: [Greeting] + [Trait Comment] + [Action Hook]
"""
from __future__ import annotations

import random
from typing import Tuple, TYPE_CHECKING

if TYPE_CHECKING:
    from src.entities.avatar import Avatar


GREETINGS = {
    "high_vibe": ["Hey hey!!", "YOOO!", "Oh my gosh, HI!", "LET'S GOOO!", "Heyyyy!"],
    "mid_vibe":  ["Hey.", "Oh, hi.", "What's up.", "Hey there.", "Sup."],
    "low_vibe":  ["...hi.", "Oh. You.", "Hmm.", "...", "Hey, I guess."],
}

TRAIT_COMMENTS = {
    "loves dancing":        ["I was literally about to dance!", "This beat is everything."],
    "tells jokes":          ["Okay I have one. Ready?", "Want to hear something funny?"],
    "hugs everyone":        ["I feel like we've met before.", "You give off great energy."],
    "vibes quietly":        ["Cool spot.", "Been here long?"],
    "nods along":           ["Yeah I feel that.", "Totally."],
    "finds the snacks":     ["Any idea where the food is?", "I heard there's snacks."],
    "checks phone":         ["Have you seen my notifs?", "I'm waiting on something."],
    "overthinks":           ["I've been thinking about this a lot.", "Does this feel weird to you?"],
    "apologises constantly": ["Sorry, is this weird?", "Hope I'm not bothering you."],
    "stares into distance": ["The world is strange, isn't it.", "I was just thinking about something."],
    "writes poetry":        ["I'm working on something, actually.", "This place is giving me ideas."],
    "sighs deeply":         ["Things have been a lot lately.", "I don't know, you know?"],
    "asks questions":       ["Can I ask you something?", "I've been wondering..."],
    "pokes things":         ["What's your deal?", "I'm very curious about people."],
    "reads everything":     ["Did you read the thing on the wall?", "I notice a lot of details."],
    "eye-rolls":            ["Bold of you to appear here.", "Classic timing."],
    "makes quips":          ["I've got thoughts.", "Careful, I have opinions."],
    "secretly helpful":     ["Actually, let me show you something.", "Here, try this instead."],
}

GENERIC_TRAIT_COMMENTS = [
    "Nice vibe you've got.",
    "This place is something.",
    "I like your energy.",
    "Interesting.",
]

ACTION_HOOKS = [
    "Wanna hang for a bit?",
    "Let's go check out the Jukebox.",
    "Heard the Firepit is lit right now.",
    "Tell me something interesting.",
    "Should we move?",
    "What's your vibe tonight?",
    "You seem cool.",
]

LISTENER_RESPONSES = {
    "high_vibe": ["YES! Let's do it!", "Absolutely!", "I'm in!", "100%!", "Let's go!"],
    "mid_vibe":  ["Sure, why not.", "Okay.", "Yeah, sounds good.", "Cool with me."],
    "low_vibe":  ["...maybe.", "Sure.", "...ok.", "I guess.", "Fine."],
}


def vibe_bracket(vibe: float) -> str:
    if vibe > 0.4:
        return "high_vibe"
    if vibe < -0.3:
        return "low_vibe"
    return "mid_vibe"


def generate_dialogue(speaker: "Avatar", listener: "Avatar") -> Tuple[str, str]:
    """
    Returns (speaker_line, listener_response).
    speaker_line: greeting + trait comment + action hook
    """
    bracket = vibe_bracket(speaker.vibe)
    greeting = random.choice(GREETINGS[bracket])

    # Find first matching trait comment
    comment = None
    shuffled_traits = list(speaker.traits)
    random.shuffle(shuffled_traits)
    for trait in shuffled_traits:
        lines = TRAIT_COMMENTS.get(trait)
        if lines:
            comment = random.choice(lines)
            break
    if comment is None:
        comment = random.choice(GENERIC_TRAIT_COMMENTS)

    hook = random.choice(ACTION_HOOKS)

    # Assemble and trim
    full = f"{greeting} {comment} {hook}"
    if len(full) > 70:
        full = full[:68] + "..."

    # Listener response
    l_bracket = vibe_bracket(listener.vibe)
    response  = random.choice(LISTENER_RESPONSES[l_bracket])

    return full, response
