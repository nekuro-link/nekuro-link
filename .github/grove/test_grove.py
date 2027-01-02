import unittest
from pathlib import Path
import tempfile
from datetime import date, datetime, timedelta
from unittest.mock import patch
import update as u
from artwork import forest


class GroveTests(unittest.TestCase):
    def test_year_and_streak(self):
        days = {date(2027, 1, 3) - timedelta(days=d): 2 for d in range(7)}
        monthly, streak = u.metrics(days, 2027)
        self.assertEqual(monthly, [6] + 11 * [0])
        self.assertEqual(streak, 7)
        days[date(2027, 1, 1)] = 0
        self.assertEqual(u.metrics(days, 2027)[1], 4)

    def test_unlock_and_retain(self):
        self.assertEqual(u.unlock([], [], False, False, [99], 6), [])
        repos = [{"stargazers_count": 1}]
        all_keys = u.unlock([], repos, True, True, [50, 50], 7)
        self.assertEqual(all_keys, list(u.BADGES))
        self.assertEqual(u.unlock(all_keys, [], False, False, [0], 0), all_keys)
        self.assertFalse(u.late("2026-12-16T14:59:59Z"))
        self.assertTrue(u.late("2026-12-16T15:00:00Z"))
        self.assertTrue(u.late("2026-12-16T20:59:59Z"))
        self.assertFalse(u.late("2026-12-16T21:00:00Z"))

    def test_invalid_data_fails_before_publishing(self):
        with patch.object(u, "calendar", return_value={}):
            with self.assertRaises(ValueError):
                u.read_calendar("test", 2024)
        with patch.object(
            u,
            "api",
            return_value={
                "data": {
                    "user": {
                        "contributionsCollection": {
                            "contributionCalendar": {
                                "totalContributions": 1,
                                "weeks": [],
                            }
                        }
                    }
                }
            },
        ):
            with self.assertRaises(ValueError):
                u.calendar("test", date(2024, 1, 1), date(2024, 1, 2))

    def test_bilingual_totals(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dest = root / "assets/grove"
            dest.mkdir(parents=True)
            for name in ("README.md", "README.en.md"):
                (root / name).write_bytes((u.ROOT / name).read_bytes())
            with (
                patch.object(u, "ROOT", root),
                patch.object(u, "DEST", dest),
                patch.object(
                    u, "repositories", return_value=[{"size": 0, "stargazers_count": 1}]
                ),
            ):
                u.publish("test", 2028, {date(2028, 1, 1): 123})
            zh = (root / "README.md").read_text()
            en = (root / "README.en.md").read_text()
            self.assertIn("2028 年共 123 次贡献", zh)
            self.assertIn("123 contributions in 2028", en)
            self.assertIn("Stargazer", en)
            self.assertIn("摘星者", zh)
            self.assertIn("assets/grove/en-night-sm.svg", en)
            self.assertEqual(
                zh.split("forest.gif?v=")[1][:12], en.split("forest.gif?v=")[1][:12]
            )

    def test_seasons_and_other_content(self):
        for month, season in [
            (3, "spring"),
            (6, "summer"),
            (9, "autumn"),
            (12, "winter"),
        ]:
            at = datetime(2028, month, 1, tzinfo=forest.BEIJING)
            self.assertEqual(forest.season_at(at), season)
            self.assertNotEqual(forest.season_at(at - timedelta(seconds=1)), season)
        original = "before\n<!-- treasure -->\n<!-- /treasure -->\nafter"
        for season in forest.SEASONS:
            updated = forest.treasure_card(original, season)
            self.assertIn(f"assets/treasure/{season}-sm.svg", updated)
            self.assertIn(f"assets/treasure/{season}.svg", updated)
            for i, marker in enumerate(("<!-- treasure -->", "<!-- /treasure -->")):
                self.assertEqual(updated.split(marker)[i], original.split(marker)[i])


if __name__ == "__main__":
    unittest.main()
