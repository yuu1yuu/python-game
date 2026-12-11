"""FastAPI score server.

Run it next to the game:

    uv run uvicorn game.server:app --port 8000

Endpoints (from the game plan in report_09.md):
    POST /scores           register one score
    GET  /scores?limit=10  ranking, highest score first
"""

from __future__ import annotations

import os

from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

from game.score_store import DEFAULT_DB_PATH, ScoreStore

store = ScoreStore(os.environ.get("SCORE_DB_PATH") or DEFAULT_DB_PATH)

app = FastAPI(title="Hoshikuzu Catcher Score API")


class ScoreIn(BaseModel):
    name: str = Field(min_length=1, max_length=10)
    score: int = Field(ge=0)


class ScoreOut(BaseModel):
    id: int
    name: str
    score: int
    created_at: str


@app.post("/scores", response_model=ScoreOut, status_code=201)
def create_score(payload: ScoreIn) -> dict:
    return store.add_score(payload.name.strip() or "PLAYER", payload.score)


@app.get("/scores", response_model=list[ScoreOut])
def list_scores(limit: int = Query(default=10, ge=1, le=100)) -> list[dict]:
    return store.top_scores(limit)


def main() -> None:
    """Entry point for the ``game-server`` command."""

    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
