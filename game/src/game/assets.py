"""Pyxel resource setup: sprites, tilemap background, sounds and BGM.

Sound layout follows the plan: BGM is music 0 (channels 0 to 2) and sound
effects start at sound 3 and play on channel 3, so effects never cut the BGM.
"""

from __future__ import annotations

import pyxel

from game import sprites

SOUND_CATCH = 3
SOUND_GOLD = 4
SOUND_DAMAGE = 5
SOUND_DECIDE = 6
SE_CHANNEL = 3
BGM_MUSIC = 0


def setup_resources() -> None:
    _setup_images()
    _setup_tilemap()
    _setup_sounds()


def _setup_images() -> None:
    for x, y, rows in sprites.SPRITE_PLACEMENTS:
        pyxel.images[0].set(x, y, rows)


def _setup_tilemap() -> None:
    """Build tilemap 0: a night sky with stars over a strip of ground."""

    tiles_x = 20  # 160 / 8
    tiles_y = 15  # 120 / 8
    rows: list[str] = []
    for ty in range(tiles_y):
        cells: list[str] = []
        for tx in range(tiles_x):
            if ty == tiles_y - 1:
                tile = sprites.TILE_GROUND if tx % 2 == 0 else sprites.TILE_GROUND_DARK
            elif (tx * 7 + ty * 13) % 11 == 0:
                tile = sprites.TILE_SKY_STAR_A
            elif (tx * 5 + ty * 3) % 13 == 0:
                tile = sprites.TILE_SKY_STAR_B
            else:
                tile = sprites.TILE_SKY
            cells.append(f"{tile[0]:02x}{tile[1]:02x}")
        rows.append(" ".join(cells))
    pyxel.tilemaps[0].set(0, 0, rows)


def _setup_sounds() -> None:
    # BGM: a gentle loop in C major. Melody, bass and arpeggio.
    pyxel.sounds[0].set(
        "e2g2c3r a2g2e2r f2a2c3r g2e2d2r",
        "t",
        "5",
        "n",
        18,
    )
    pyxel.sounds[1].set(
        "c1rrr c1rrr f1rrr g1rrr",
        "t",
        "4",
        "n",
        18,
    )
    pyxel.sounds[2].set(
        "c3e3g3e3 a2c3e3c3 f2a2c3a2 g2b2d3b2",
        "p",
        "2",
        "n",
        18,
    )
    pyxel.musics[BGM_MUSIC].set([0], [1], [2], [])

    # Sound effects, from sound 3 as planned.
    pyxel.sounds[SOUND_CATCH].set("c3e3", "p", "6", "n", 8)
    pyxel.sounds[SOUND_GOLD].set("c3e3g3c4", "p", "6", "n", 8)
    pyxel.sounds[SOUND_DAMAGE].set("c2a1f1", "n", "7", "f", 10)
    pyxel.sounds[SOUND_DECIDE].set("g2c3", "p", "6", "n", 8)


def play_se(sound: int) -> None:
    pyxel.play(SE_CHANNEL, sound)
