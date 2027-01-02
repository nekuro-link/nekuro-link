import unittest
from xml.etree import ElementTree as ET
from pathlib import Path
import tempfile
from datetime import date, datetime, timedelta
from unittest.mock import patch
import update as u
from artwork import forest


class GroveTests(unittest.TestCase):
    def test_monthly_counts(self):
        days = {date(2027, 1, 3) - timedelta(days=d): 2 for d in range(7)}
        self.assertEqual(u.monthly_counts(days, 2027), [6] + 11 * [0])
        self.assertEqual(u.monthly_counts(days, 2026), [0] * 11 + [8])

    def test_heading_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "heading.svg"
            for en in (False, True):
                for mobile in (False, True):
                    for dark in (False, True):
                        u.forest_heading(path, 2027, 1234, dark, mobile, en)
                        svg = ET.parse(path).getroot()
                        self.assertEqual(svg.get("height"), "61")
                        self.assertEqual(svg.get("width"), "400" if mobile else "800")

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
                patch.object(u, "api", side_effect=AssertionError("Unexpected API call")),
            ):
                u.publish(2028, {date(2028, 1, 1): 123})
            self.assertFalse((dest / "unlocked.json").exists())
            zh = (root / "README.md").read_text()
            en = (root / "README.en.md").read_text()
            self.assertIn("2028 年共 123 次贡献", zh)
            self.assertIn("123 contributions in 2028", en)
            self.assertIn('alt="Contribution Forest"', en)
            self.assertIn('alt="贡献森林"', zh)
            self.assertNotIn("achievement", en.lower())
            self.assertNotIn("像素成就", zh)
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
