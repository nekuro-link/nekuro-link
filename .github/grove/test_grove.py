import unittest
from datetime import date, datetime, timedelta
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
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
        original = (u.ROOT / "README.md").read_text()
        with (
            TemporaryDirectory() as folder,
            patch.object(forest, "ROOT", Path(folder)),
            redirect_stdout(StringIO()),
        ):
            (Path(folder) / "assets").symlink_to(
                u.ROOT / "assets", target_is_directory=True
            )
            md = Path(folder) / "README.md"
            md.write_text(original)
            for season in forest.SEASONS:
                forest.switch(season, "rain")
                updated = md.read_text()
                self.assertIn(f"assets/treasure/{season}-sm.svg", updated)
                self.assertIn(f"assets/treasure/{season}.svg", updated)
                self.assertEqual(
                    updated.split("<!-- treasure -->")[0].splitlines()[2:],
                    original.split("<!-- treasure -->")[0].splitlines()[2:],
                )
                self.assertEqual(
                    updated.split("<!-- /treasure -->")[1],
                    original.split("<!-- /treasure -->")[1],
                )


if __name__ == "__main__":
    unittest.main()
