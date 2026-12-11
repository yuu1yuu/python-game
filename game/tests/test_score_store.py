import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from game.score_store import ScoreStore  # noqa: E402


class ScoreStoreTest(unittest.TestCase):
    def test_add_and_ranking_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = ScoreStore(Path(tmp) / "scores.db")
            first = store.add_score("YUI", 1250)
            store.add_score("AAA", 300)
            store.add_score("BBB", 2000)

            self.assertEqual(first["name"], "YUI")
            self.assertEqual(first["score"], 1250)
            self.assertIn("created_at", first)

            ranking = store.top_scores(limit=2)
            self.assertEqual([entry["name"] for entry in ranking], ["BBB", "YUI"])


if __name__ == "__main__":
    unittest.main()
