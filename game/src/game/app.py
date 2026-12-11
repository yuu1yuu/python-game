"""Pyxel application: title, game and score screens.

Screen flow (from report_09.md):
    title --ENTER--> game --time up or life 0--> score --ENTER--> title
On the score screen the first ENTER registers the score through the FastAPI
server and shows the ranking; the next ENTER returns to the title.
"""

from __future__ import annotations

import queue
import threading
from enum import Enum, auto

import pyxel

from game import assets, sprites
from game.logic import BASKET_Y, SCREEN_HEIGHT, SCREEN_WIDTH, GameState, ItemKind
from game.score_client import ScoreClient, ScoreClientError

MAX_NAME_LENGTH = 10


class Scene(Enum):
    TITLE = auto()
    PLAYING = auto()
    SCORE = auto()


class ScorePhase(Enum):
    INPUT = auto()
    SENDING = auto()
    DONE = auto()


def _text_center(y: int, text: str, color: int) -> None:
    x = (SCREEN_WIDTH - len(text) * 4) // 2
    pyxel.text(x, y, text, color)


def _name_key_map() -> dict[int, str]:
    """Map Pyxel key codes to the characters allowed in a player name."""

    mapping: dict[int, str] = {}
    for char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789":
        mapping[getattr(pyxel, f"KEY_{char}")] = char
    mapping[pyxel.KEY_UNDERSCORE] = "_"
    mapping[pyxel.KEY_MINUS] = "-"
    return mapping


class App:
    def __init__(
        self,
        score_client: ScoreClient | None = None,
        *,
        run: bool = True,
        headless: bool = False,
    ) -> None:
        pyxel.init(
            SCREEN_WIDTH,
            SCREEN_HEIGHT,
            title="Hoshikuzu Catcher",
            fps=30,
            headless=headless,
        )
        assets.setup_resources()

        self.score_client = score_client or ScoreClient()
        self.scene = Scene.TITLE
        self.state = GameState()
        self.name = ""
        self.score_phase = ScorePhase.INPUT
        self.ranking: list[dict] = []
        self.score_message = ""
        self.damage_timer = 0
        self._name_keys = _name_key_map()
        self._score_results: queue.Queue = queue.Queue()

        pyxel.playm(assets.BGM_MUSIC, loop=True)
        if run:
            pyxel.run(self.update, self.draw)

    # ---------------------------------------------------------------- update
    def update(self) -> None:
        if self.scene is Scene.TITLE:
            self._update_title()
        elif self.scene is Scene.PLAYING:
            self._update_playing()
        else:
            self._update_score()

    def _enter_pressed(self) -> bool:
        return pyxel.btnp(pyxel.KEY_RETURN) or pyxel.btnp(pyxel.KEY_KP_ENTER)

    def _update_title(self) -> None:
        if self._enter_pressed():
            assets.play_se(assets.SOUND_DECIDE)
            self.state = GameState()
            self.damage_timer = 0
            self.scene = Scene.PLAYING

    def _update_playing(self) -> None:
        direction = 0
        if pyxel.btn(pyxel.KEY_LEFT) or pyxel.btn(pyxel.KEY_A):
            direction -= 1
        if pyxel.btn(pyxel.KEY_RIGHT) or pyxel.btn(pyxel.KEY_D):
            direction += 1

        for kind in self.state.update(direction):
            if kind is ItemKind.BOMB:
                assets.play_se(assets.SOUND_DAMAGE)
                self.damage_timer = 12
            elif kind is ItemKind.GOLD_STAR:
                assets.play_se(assets.SOUND_GOLD)
            else:
                assets.play_se(assets.SOUND_CATCH)

        if self.damage_timer > 0:
            self.damage_timer -= 1

        if self.state.finished:
            self.name = ""
            self.ranking = []
            self.score_message = ""
            self.score_phase = ScorePhase.INPUT
            self.scene = Scene.SCORE

    def _update_score(self) -> None:
        if self.score_phase is ScorePhase.INPUT:
            self._update_name_input()
            if self._enter_pressed():
                assets.play_se(assets.SOUND_DECIDE)
                self._submit_score()
        elif self.score_phase is ScorePhase.SENDING:
            self._poll_score_result()
        elif self._enter_pressed():
            assets.play_se(assets.SOUND_DECIDE)
            self.scene = Scene.TITLE

    def _update_name_input(self) -> None:
        # Name entry uses pyxel.input_keys, as planned in report_09.md.
        for key in pyxel.input_keys:
            if key == pyxel.KEY_BACKSPACE:
                self.name = self.name[:-1]
            elif key in self._name_keys and len(self.name) < MAX_NAME_LENGTH:
                self.name += self._name_keys[key]

    def _submit_score(self) -> None:
        name = self.name or "PLAYER"
        score = self.state.score
        self.score_phase = ScorePhase.SENDING
        self.score_message = "SENDING..."

        def worker() -> None:
            try:
                ranking = self.score_client.submit_and_fetch(name, score, limit=10)
                self._score_results.put((ranking, ""))
            except ScoreClientError:
                self._score_results.put(([], "SERVER OFFLINE - SCORE NOT SAVED"))

        # The HTTP request runs in a thread so the game never freezes,
        # even when the score server has not been started.
        threading.Thread(target=worker, daemon=True).start()

    def _poll_score_result(self) -> None:
        try:
            ranking, message = self._score_results.get_nowait()
        except queue.Empty:
            return
        self.ranking = ranking
        self.score_message = message
        self.score_phase = ScorePhase.DONE

    # ------------------------------------------------------------------ draw
    def draw(self) -> None:
        pyxel.cls(1)
        pyxel.bltm(0, 0, 0, 0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        if self.scene is Scene.TITLE:
            self._draw_title()
        elif self.scene is Scene.PLAYING:
            self._draw_playing()
        else:
            self._draw_score()

    def _draw_title(self) -> None:
        _text_center(18, "HOSHIKUZU", 10)
        _text_center(28, "CATCHER", 10)
        pyxel.blt(52, 44, 0, *sprites.STAR_SRC, 0)
        pyxel.blt(76, 42, 0, *sprites.GOLD_STAR_SRC, 0)
        pyxel.blt(100, 44, 0, *sprites.STAR_SRC, 0)
        pyxel.blt(72, 58, 0, *sprites.BASKET_SRC, 0)

        _text_center(82, "CATCH STARS, AVOID BOMBS!", 7)
        _text_center(92, "LEFT / RIGHT : MOVE", 6)
        if (pyxel.frame_count // 15) % 2 == 0:
            _text_center(104, "PRESS ENTER TO START", 7)

    def _draw_playing(self) -> None:
        state = self.state

        for item in state.items:
            if item.kind is ItemKind.STAR:
                src = sprites.STAR_SRC
            elif item.kind is ItemKind.GOLD_STAR:
                src = sprites.GOLD_STAR_SRC
            else:
                src = sprites.BOMB_SRC
            pyxel.blt(int(item.x), int(item.y), 0, *src, 0)

        # Blink the basket briefly after taking damage.
        if self.damage_timer == 0 or (pyxel.frame_count // 3) % 2 == 0:
            pyxel.blt(int(state.basket_x), BASKET_Y, 0, *sprites.BASKET_SRC, 0)

        if state.last_gain_timer > 0:
            gain_text = f"+{state.last_gain}"
            pyxel.text(
                int(state.basket_x) + 4,
                BASKET_Y - 10 - (30 - state.last_gain_timer) // 6,
                gain_text,
                10,
            )

        self._draw_hud()

        if self.damage_timer > 0:
            pyxel.rectb(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 8)

    def _draw_hud(self) -> None:
        state = self.state
        pyxel.rect(0, 0, SCREEN_WIDTH, 11, 0)
        pyxel.text(4, 3, f"SCORE {state.score}", 7)

        time_color = 8 if state.seconds_left <= 10 else 7
        pyxel.text(62, 3, f"TIME {state.seconds_left:2d}", time_color)

        if state.combo >= 2:
            pyxel.text(98, 3, f"{state.combo} COMBO", 10)

        for i in range(state.life):
            pyxel.blt(SCREEN_WIDTH - 12 - i * 10, 2, 0, *sprites.HEART_SRC, 0)

    def _draw_score(self) -> None:
        state = self.state
        _text_center(6, "RESULT", 10)
        _text_center(16, f"SCORE {state.score}   MAX COMBO {state.max_combo}", 7)

        if self.score_phase is ScorePhase.INPUT:
            cursor = "_" if (pyxel.frame_count // 15) % 2 == 0 else " "
            _text_center(32, f"NAME: {self.name}{cursor}", 7)
            _text_center(46, "TYPE YOUR NAME (A-Z 0-9)", 6)
            _text_center(56, "BACKSPACE: DELETE", 6)
            _text_center(72, "ENTER: SUBMIT SCORE", 7)
            _text_center(84, "START THE SCORE SERVER FIRST", 6)
            _text_center(92, "uv run game-server", 6)
            return

        if self.score_phase is ScorePhase.SENDING:
            _text_center(40, self.score_message, 7)
            return

        _text_center(26, "- RANKING TOP 10 -", 10)
        if self.score_message:
            _text_center(38, self.score_message, 8)
        elif not self.ranking:
            _text_center(38, "NO SCORES YET", 6)
        for i, entry in enumerate(self.ranking[:10]):
            name = str(entry.get("name", ""))[:10]
            line = f"{i + 1:2d}. {name:<10s} {int(entry.get('score', 0)):6d}"
            color = 10 if i == 0 else 7
            pyxel.text(36, 36 + i * 7, line, color)
        _text_center(107, "ENTER: TITLE", 6)


def main() -> None:
    App()


if __name__ == "__main__":
    main()
