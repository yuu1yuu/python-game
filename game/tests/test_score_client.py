import io
import json
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from game.score_client import ScoreClient, ScoreClientError  # noqa: E402


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
        return False


class ScoreClientTest(unittest.TestCase):
    def test_submit_and_fetch(self) -> None:
        responses = [
            FakeResponse(json.dumps({"id": 1, "name": "YUI", "score": 1250}).encode()),
            FakeResponse(json.dumps([{"id": 1, "name": "YUI", "score": 1250}]).encode()),
        ]
        requests = []

        def fake_urlopen(request, timeout):
            requests.append(request)
            return responses.pop(0)

        client = ScoreClient(base_url="http://example.test:8000/")
        with mock.patch("urllib.request.urlopen", fake_urlopen):
            ranking = client.submit_and_fetch("YUI", 1250)

        self.assertEqual(ranking[0]["score"], 1250)
        self.assertEqual(requests[0].full_url, "http://example.test:8000/scores")
        self.assertEqual(requests[0].get_method(), "POST")
        self.assertEqual(
            json.loads(requests[0].data.decode("utf-8")),
            {"name": "YUI", "score": 1250},
        )
        self.assertEqual(
            requests[1].full_url,
            "http://example.test:8000/scores?limit=10",
        )

    def test_offline_server_raises_client_error(self) -> None:
        client = ScoreClient(base_url="http://127.0.0.1:9")
        with mock.patch(
            "urllib.request.urlopen",
            side_effect=urllib.error.URLError("connection refused"),
        ):
            with self.assertRaises(ScoreClientError):
                client.fetch_ranking()


if __name__ == "__main__":
    unittest.main()
