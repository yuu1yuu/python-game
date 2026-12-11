"""Pixel-art data for the game.

The plan originally used Pyxel Editor assets. Keeping the same sprite sizes
(16x16 basket, 8x8 items) as string data means the game runs as-is, and each
sprite can later be replaced by a .pyxres resource drawn in Pyxel Editor
without changing the game logic.

Each character is a Pyxel palette index in hexadecimal. 0 is transparent
when the sprite is drawn with colkey=0.
"""

# Basket, 16x16, drawn at image bank 0 position (0, 0).
BASKET = [
    "0000000000000000",
    "0009999999999000",
    "009aaaaaaaaaa900",
    "09aaaaaaaaaaaa90",
    "9aaaaaaaaaaaaaa9",
    "9444444444444449",
    "0494949494949490",
    "0494949494949490",
    "0049494949494900",
    "0049494949494900",
    "0004949494949000",
    "0004949494949000",
    "0000444444440000",
    "0000000000000000",
    "0000000000000000",
    "0000000000000000",
]

# Star, 8x8. Color 7 (white) with a light-blue core.
STAR = [
    "00077000",
    "00077000",
    "077cc770",
    "777cc777",
    "077cc770",
    "007cc700",
    "07000700",
    "70000070",
]

# Gold star, 8x8. Same shape, yellow and orange.
GOLD_STAR = [
    "000aa000",
    "000aa000",
    "0aa99aa0",
    "aaa99aaa",
    "0aa99aa0",
    "00a99a00",
    "0a0000a0",
    "a000000a",
]

# Bomb, 8x8.
BOMB = [
    "00000880",
    "00008800",
    "00066000",
    "06666660",
    "67666666",
    "66666666",
    "06666660",
    "00066000",
]

# Heart for the life display, 8x8.
HEART = [
    "08800880",
    "88888888",
    "8e888e88",
    "88888888",
    "08888880",
    "00888800",
    "00088000",
    "00000000",
]

# Background tiles, each 8x8. They are placed on image bank row y=16,
# which is tile row 2 for the tilemap.
SKY_TILE = ["11111111"] * 8
SKY_STAR_TILE_A = [
    "11111111",
    "11171111",
    "11111111",
    "11111111",
    "11111111",
    "11111111",
    "11111111",
    "11111111",
]
SKY_STAR_TILE_B = [
    "11111111",
    "11111111",
    "11111111",
    "11111111",
    "11111111",
    "11611111",
    "11111111",
    "11111111",
]
GROUND_TILE = [
    "33333333",
    "3b33b33b",
    "44444444",
    "49449449",
    "44444444",
    "44944494",
    "44444444",
    "44444444",
]
GROUND_DARK_TILE = [
    "44444444",
    "44944494",
    "44444444",
    "44494444",
    "44444444",
    "49444449",
    "44444444",
    "44444444",
]

# (x, y, rows) placements in image bank 0.
SPRITE_PLACEMENTS = [
    (0, 0, BASKET),
    (16, 0, STAR),
    (24, 0, GOLD_STAR),
    (32, 0, BOMB),
    (40, 0, HEART),
    (0, 16, SKY_TILE),
    (8, 16, SKY_STAR_TILE_A),
    (16, 16, SKY_STAR_TILE_B),
    (24, 16, GROUND_TILE),
    (32, 16, GROUND_DARK_TILE),
]

# Tile coordinates (tile_x, tile_y) used by tilemap 0.
TILE_SKY = (0, 2)
TILE_SKY_STAR_A = (1, 2)
TILE_SKY_STAR_B = (2, 2)
TILE_GROUND = (3, 2)
TILE_GROUND_DARK = (4, 2)

# Sprite source positions (u, v, width, height) in image bank 0.
BASKET_SRC = (0, 0, 16, 16)
STAR_SRC = (16, 0, 8, 8)
GOLD_STAR_SRC = (24, 0, 8, 8)
BOMB_SRC = (32, 0, 8, 8)
HEART_SRC = (40, 0, 8, 8)
