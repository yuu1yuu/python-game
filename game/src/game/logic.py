"""Pure game logic for Hoshikuzu Catcher.

This module intentionally does not import Pyxel so the rules can be unit
tested without opening a window.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import Enum

SCREEN_WIDTH = 160
SCREEN_HEIGHT = 120
FPS = 30
GAME_SECONDS = 60
GAME_FRAMES = GAME_SECONDS * FPS
MAX_LIFE = 3

BASKET_WIDTH = 16
BASKET_HEIGHT = 16
BASKET_Y = 98
BASKET_SPEED = 2.4

ITEM_SIZE = 8
STAR_SCORE = 10
GOLD_STAR_SCORE = 50
MAX_COMBO_BONUS = 20


class ItemKind(Enum):
    STAR = "star"
    GOLD_STAR = "gold_star"
    BOMB = "bomb"

    @property
    def score(self) -> int:
        if self is ItemKind.STAR:
            return STAR_SCORE
        if self is ItemKind.GOLD_STAR:
            return GOLD_STAR_SCORE
        return 0

    @property
    def is_star(self) -> bool:
        return self in (ItemKind.STAR, ItemKind.GOLD_STAR)


@dataclass
class FallingItem:
    kind: ItemKind
    x: float
    y: float
    speed: float

    def update(self) -> None:
        self.y += self.speed

    @property
    def center_x(self) -> float:
        return self.x + ITEM_SIZE / 2

    @property
    def bottom(self) -> float:
        return self.y + ITEM_SIZE


def combo_bonus(combo: int) -> int:
    """Bonus for a catch that reaches ``combo`` consecutive stars.

    The first star has no bonus. From the second consecutive star the bonus
    grows by 2 points per combo step, capped at MAX_COMBO_BONUS.
    """

    if combo < 2:
        return 0
    return min(MAX_COMBO_BONUS, (combo - 1) * 2)


@dataclass
class GameState:
    """State and rules for one 60 second run."""

    rng: random.Random = field(default_factory=random.Random)
    basket_x: float = (SCREEN_WIDTH - BASKET_WIDTH) / 2
    items: list[FallingItem] = field(default_factory=list)
    score: int = 0
    life: int = MAX_LIFE
    combo: int = 0
    max_combo: int = 0
    frames_left: int = GAME_FRAMES
    spawn_timer: int = 0
    finished: bool = False
    last_gain: int = 0
    last_gain_timer: int = 0

    @property
    def seconds_left(self) -> int:
        # Show 60 at the start and 0 only when time is really over.
        return (self.frames_left + FPS - 1) // FPS if self.frames_left > 0 else 0

    @property
    def elapsed_ratio(self) -> float:
        return 1.0 - (self.frames_left / GAME_FRAMES)

    def move_basket(self, direction: int) -> None:
        """Move the basket. ``direction`` is -1, 0 or 1."""

        self.basket_x += direction * BASKET_SPEED
        self.basket_x = max(0.0, min(SCREEN_WIDTH - BASKET_WIDTH, self.basket_x))

    def spawn_item(self) -> FallingItem:
        roll = self.rng.random()
        # Bombs become a little more common in the second half.
        bomb_rate = 0.18 + 0.10 * self.elapsed_ratio
        gold_rate = 0.10
        if roll < bomb_rate:
            kind = ItemKind.BOMB
        elif roll < bomb_rate + gold_rate:
            kind = ItemKind.GOLD_STAR
        else:
            kind = ItemKind.STAR

        speed = self.rng.uniform(1.0, 1.5) + 0.8 * self.elapsed_ratio
        item = FallingItem(
            kind=kind,
            x=self.rng.uniform(2, SCREEN_WIDTH - ITEM_SIZE - 2),
            y=-ITEM_SIZE,
            speed=speed,
        )
        self.items.append(item)
        return item

    def _is_caught(self, item: FallingItem) -> bool:
        # Catch with the mouth of the basket, not with its whole sprite.
        mouth_left = self.basket_x + 1
        mouth_right = self.basket_x + BASKET_WIDTH - 1
        mouth_top = BASKET_Y + 2
        mouth_bottom = BASKET_Y + 9
        return (
            mouth_left <= item.center_x <= mouth_right
            and mouth_top <= item.bottom <= mouth_bottom + item.speed
        )

    def update(self, direction: int = 0) -> list[ItemKind]:
        """Advance one frame.

        Returns the kinds of items caught in this frame so the Pyxel layer
        can play the matching sound effects.
        """

        if self.finished:
            return []

        self.move_basket(direction)
        self.frames_left -= 1
        if self.last_gain_timer > 0:
            self.last_gain_timer -= 1

        self.spawn_timer -= 1
        if self.spawn_timer <= 0:
            self.spawn_item()
            # Spawn a little faster as time passes: every 18 to 11 frames.
            self.spawn_timer = round(18 - 7 * self.elapsed_ratio)

        caught: list[ItemKind] = []
        remaining: list[FallingItem] = []
        for item in self.items:
            item.update()
            if self._is_caught(item):
                caught.append(item.kind)
                self._apply_catch(item.kind)
            elif item.y > SCREEN_HEIGHT:
                if item.kind.is_star:
                    self.combo = 0
            else:
                remaining.append(item)
        self.items = remaining

        if self.life <= 0 or self.frames_left <= 0:
            self.frames_left = max(0, self.frames_left)
            self.finished = True
        return caught

    def _apply_catch(self, kind: ItemKind) -> None:
        if kind is ItemKind.BOMB:
            self.life -= 1
            self.combo = 0
            self.last_gain = 0
            self.last_gain_timer = 0
            return

        self.combo += 1
        self.max_combo = max(self.max_combo, self.combo)
        self.last_gain = kind.score + combo_bonus(self.combo)
        self.last_gain_timer = FPS
        self.score += self.last_gain
