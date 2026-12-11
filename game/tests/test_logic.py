import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from game.logic import (  # noqa: E402
    BASKET_Y,
    GAME_FRAMES,
    FallingItem,
    GameState,
    ItemKind,
    combo_bonus,
)
from game.sprites import SPRITE_PLACEMENTS  # noqa: E402


def drop_on_basket(state: GameState, kind: ItemKind) -> None:
    """Place an item so the next update catches it."""

    state.items.append(
        FallingItem(
            kind=kind,
            x=state.basket_x + 4,
            y=BASKET_Y - 4,
            speed=1.0,
        )
    )
    state.spawn_timer = 999  # keep the test free of random spawns
    state.update(0)


class ComboBonusTest(unittest.TestCase):
    def test_bonus_grows_and_caps(self) -> None:
        self.assertEqual(combo_bonus(1), 0)
        self.assertEqual(combo_bonus(2), 2)
        self.assertEqual(combo_bonus(3), 4)
        self.assertEqual(combo_bonus(100), 20)


class GameStateTest(unittest.TestCase):
    def make_state(self) -> GameState:
        return GameState(rng=random.Random(0))

    def test_star_and_gold_scores_with_combo(self) -> None:
        state = self.make_state()
        drop_on_basket(state, ItemKind.STAR)
        self.assertEqual(state.score, 10)
        drop_on_basket(state, ItemKind.GOLD_STAR)
        # 50 points plus the 2 point bonus for a 2 combo.
        self.assertEqual(state.score, 62)
        self.assertEqual(state.max_combo, 2)

    def test_bomb_costs_life_and_resets_combo(self) -> None:
        state = self.make_state()
        drop_on_basket(state, ItemKind.STAR)
        drop_on_basket(state, ItemKind.BOMB)
        self.assertEqual(state.life, 2)
        self.assertEqual(state.combo, 0)
        self.assertFalse(state.finished)

    def test_game_ends_when_life_runs_out(self) -> None:
        state = self.make_state()
        for _ in range(3):
            drop_on_basket(state, ItemKind.BOMB)
        self.assertEqual(state.life, 0)
        self.assertTrue(state.finished)

    def test_game_ends_after_sixty_seconds(self) -> None:
        state = self.make_state()
        state.frames_left = 1
        state.spawn_timer = 999
        state.update(0)
        self.assertTrue(state.finished)
        self.assertEqual(state.seconds_left, 0)
        self.assertEqual(GAME_FRAMES, 60 * 30)

    def test_missed_star_resets_combo(self) -> None:
        state = self.make_state()
        drop_on_basket(state, ItemKind.STAR)
        self.assertEqual(state.combo, 1)
        state.items.append(FallingItem(ItemKind.STAR, x=0, y=119, speed=2.0))
        state.spawn_timer = 999
        state.update(0)
        self.assertEqual(state.combo, 0)

    def test_basket_stays_on_screen(self) -> None:
        state = self.make_state()
        for _ in range(200):
            state.move_basket(-1)
        self.assertEqual(state.basket_x, 0)
        for _ in range(400):
            state.move_basket(1)
        self.assertEqual(state.basket_x, 160 - 16)


class SpriteDataTest(unittest.TestCase):
    def test_sprite_rows_are_rectangles(self) -> None:
        for x, y, rows in SPRITE_PLACEMENTS:
            widths = {len(row) for row in rows}
            self.assertEqual(len(widths), 1, f"sprite at {(x, y)} is not rectangular")
            for row in rows:
                int(row, 16)  # every character must be a palette index


if __name__ == "__main__":
    unittest.main()
