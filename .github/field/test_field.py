from contextlib import redirect_stdout
from datetime import datetime, timedelta, date
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
import publish as px
from publish import sky, forest


class FieldTest(unittest.TestCase):
    def test_moon(self):
        # USNO December 2026, sampled at 13 UTC (21 Beijing).
        for day, key, lit in [
            (9, "新月", 0),
            (17, "上弦月", 0.53),
            (24, "满月", 1),
            (31, "下弦月", 0.42),
        ]:
            _, v, name = sky.moon(date(2026, 12, day))
            self.assertEqual(key, name)
            self.assertAlmostEqual(lit, v, delta=0.02)

    def test_selection(self):
        weather_seen = set()
        visitors = set()
        for i in range(365):
            now = datetime(2027, 1, 1, tzinfo=forest.BEIJING) + timedelta(days=i)
            season = forest.season_at(now)
            for hour in (0, 6, 10, 12, 15, 18, 20, 23):
                t = now.replace(hour=hour)
                scene = forest.routine(t)
                _, w, p, _ = sky.conditions(t, season, scene)
                if w == 5:
                    self.assertEqual(season, "winter")
                if w == 4:
                    self.assertEqual(season, "summer")
                if p == 0:
                    self.assertEqual(scene, "guest")
                weather_seen.add(w)
                visitors.add(p)
        self.assertEqual(len(visitors), 6)
        self.assertEqual(len(weather_seen), 6)

    def test_scenes(self):
        for season in forest.SEASONS:
            for scene in forest.SCENES:
                img = sky.draw(
                    season, scene, sky.conditions(datetime(2026, 12, 17), season, scene)
                )
                ET.fromstring(img)
                self.assertNotIn("script", img.lower())
                self.assertNotIn("https:", img)

    def test_notebook(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            (root / "assets").mkdir()
            md = root / "README.md"
            original = (forest.ROOT / "README.md").read_text()
            md.write_text(original)
            en = root / "README.en.md"
            en.write_text((forest.ROOT / en.name).read_text())
            output = root / "assets/field"
            for m in [3, 6, 9, 12]:
                now = datetime(2027, m, 1, 20, tzinfo=forest.BEIJING)
                px.build(root, now)
                season = forest.season_at(now)
                self.assertIn(f"treasure/en-{season}.svg", en.read_text())
                self.assertIn(season.title() + "&nbsp;·&nbsp;Night", en.read_text())
                self.assertIn("Visitor&nbsp;·&nbsp;", en.read_text())
                self.assertIn("assets/field/en-night-sm.svg", en.read_text())
                self.assertIn(
                    md.read_text().split("banner.svg?v=")[1][:12], en.read_text()
                )
                self.assertNotRegex(en.read_text(), r"[一-龥]{5,}")
                self.assertIn(
                    "treasure/" + forest.season_at(now) + ".svg", md.read_text()
                )
            self.assertEqual(
                len(json.loads((output / "record.json").read_text())["seasons"]), 4
            )
            before = md.read_text()
            en_before = en.read_text()
            px.build(root, now)
            self.assertEqual(md.read_text(), before)
            self.assertEqual(en.read_text(), en_before)
            for key in ["<!-- /forest -->", "<!-- /treasure -->"]:
                self.assertEqual(
                    before.split(key)[1].split("<!-- field -->")[0],
                    original.split(key)[1].split("<!-- field -->")[0],
                )
            self.assertEqual(before.count("<details>"), 2)


if __name__ == "__main__":
    unittest.main()
