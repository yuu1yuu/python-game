"""Hoshikuzu Catcher: a Pyxel game with a FastAPI score server."""


def main() -> None:
    # Imported lazily so importing the package (for example from the score
    # server) does not require Pyxel to be initialised.
    from game.app import main as app_main

    app_main()
