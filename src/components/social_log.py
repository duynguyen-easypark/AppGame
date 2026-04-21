"""
Social Log: right-side panel showing interaction history.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import List

import pygame

from constants import (
    PANEL_WIDTH, WINDOW_HEIGHT,
    LOG_MAX_ENTRIES, LOG_FONT_SIZE, LOG_LINE_HEIGHT,
    PANEL_COLOR,
)


@dataclass
class LogEntry:
    timestamp: float
    text:      str
    color:     tuple = (200, 200, 200)


class SocialLog:
    def __init__(self, surface: pygame.Surface) -> None:
        self.surface = surface
        self.entries: deque[LogEntry] = deque(maxlen=LOG_MAX_ENTRIES)
        self.font     = pygame.font.SysFont("segoeui", LOG_FONT_SIZE)
        self.title_f  = pygame.font.SysFont("segoeui", 14, bold=True)
        self.scroll_offset = 0  # reserved for future scroll support

    def add_entry(self, text: str, color: tuple = (200, 200, 200)) -> None:
        self.entries.append(LogEntry(timestamp=0.0, text=text, color=color))

    def render(self, game_time: float) -> None:
        w = self.surface.get_width()
        h = self.surface.get_height()

        self.surface.fill(PANEL_COLOR)

        # Divider line
        pygame.draw.line(self.surface, (50, 50, 80), (0, 0), (0, h), 2)

        # Title
        title = self.title_f.render("Social Log", True, (160, 160, 220))
        self.surface.blit(title, (10, 8))
        pygame.draw.line(self.surface, (40, 40, 70), (8, 28), (w - 8, 28), 1)

        # Entries — newest at bottom
        max_lines = (h - 40) // LOG_LINE_HEIGHT
        visible   = list(self.entries)[-max_lines:]
        y = 36

        for entry in visible:
            lines = self._wrap_text(entry.text, w - 16)
            for line in lines:
                surf = self.font.render(line, True, entry.color)
                self.surface.blit(surf, (8, y))
                y += LOG_LINE_HEIGHT
                if y > h - 10:
                    return

    def _wrap_text(self, text: str, max_width: int) -> List[str]:
        words = text.split()
        lines: List[str] = []
        current = ""
        for word in words:
            test = f"{current} {word}".strip()
            if self.font.size(test)[0] <= max_width:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines or [""]
