"""HTTP client used by the game to talk to the FastAPI score server.

Only the standard library is used, so the game itself needs no extra HTTP
dependency. Every call raises ScoreClientError on failure; the game catches
it and keeps running even when the server is not started.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "http://127.0.0.1:8000"


class ScoreClientError(Exception):
    """Raised when the score server cannot be reached or replies badly."""


class ScoreClient:
    def __init__(self, base_url: str | None = None, timeout: float = 3.0) -> None:
        self.base_url = (base_url or os.environ.get("SCORE_API_URL") or DEFAULT_BASE_URL)
        self.base_url = self.base_url.rstrip("/")
        self.timeout = timeout

    def submit_score(self, name: str, score: int) -> dict:
        payload = json.dumps({"name": name, "score": score}).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}/scores",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        return self._request_json(request)

    def fetch_ranking(self, limit: int = 10) -> list[dict]:
        request = urllib.request.Request(
            f"{self.base_url}/scores?limit={limit}",
            method="GET",
        )
        result = self._request_json(request)
        if not isinstance(result, list):
            raise ScoreClientError("Ranking response was not a list")
        return result

    def submit_and_fetch(self, name: str, score: int, limit: int = 10) -> list[dict]:
        self.submit_score(name, score)
        return self.fetch_ranking(limit)

    def _request_json(self, request: urllib.request.Request):
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = response.read().decode("utf-8")
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise ScoreClientError(str(exc)) from exc
        try:
            return json.loads(body)
        except json.JSONDecodeError as exc:
            raise ScoreClientError("Score server returned invalid JSON") from exc
