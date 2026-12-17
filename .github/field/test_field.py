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

    def test_wind_layers(self):
        from base64 import b64decode
        from struct import unpack

        for season in forest.SEASONS:
            for phase in sky.PHASE:
                layers = sky.breeze.read_layers(season + phase)
                self.assertEqual(
                    {data[0] for *_, data, png in layers if data}, set(sky.breeze.FLEX)
                )
                for x, y, w, h, info, png in layers:
                    content = b64decode(png, validate=True)
                    self.assertTrue(content.startswith(b"\x89PNG\r\n\x1a\n"))
                    self.assertEqual(unpack(">II", content[16:24]), (w, h))

    def test_wind_strength_and_loop(self):
        b = sky.breeze
        for weather in range(len(sky.WEATHER)):
            for kind in b.FLEX:
                for variant in range(5):
                    pts = [
                        b.offset(i / 100, kind, variant, b.WIND[weather])
                        for i in range(101)
                    ]
                    self.assertEqual(pts[0], pts[-1])
                    self.assertTrue(all(max(abs(x), abs(y)) <= 6 for x, y in pts))

        def spread(season, weather):
            dx = [
                b.offset(i / 100, "crown", 2, b.strength(season, weather))[0]
                for i in range(100)
            ]
            return max(dx) - min(dx)

        self.assertGreater(spread("winter", 5), 0)
        self.assertGreater(spread("summer", 4), spread("summer", 0))
        self.assertLess(b.strength("winter", 0), b.strength("summer", 0))

    def test_wind_weather(self):
        lunar = sky.moon(date(2026, 12, 17))
        for season in forest.SEASONS:
            for weather in set(sky.PALETTES[season]):
                pic = sky.draw(season, "day", (1, weather, 1, lunar))
                self.assertIn("animation:windcrown", pic)
                self.assertIn("animation:windfir", pic)
                self.assertEqual("animation:ripple " in pic, weather in (3, 4))
                self.assertEqual(
                    "animation:flipbutterflies " in pic,
                    season in ("spring", "summer") and weather not in (3, 4),
                )
                if season == "winter":
                    self.assertEqual("animation:snow " in pic, weather == 5)
                self.assertIn("circle{animation:none!important}", pic)

    def test_chase_sheet(self):
        from struct import unpack

        for key in ("chase", "play"):
            png = (sky.ART / (key + ".png")).read_bytes()
            self.assertEqual(unpack(">II", png[16:24]), (88 * 8, 80 * 6))
            body = sky.cat_sheet(key)
            self.assertIn('x="222" y="60" width="88"', body)
            self.assertEqual(body.count("transform:translate("), 48)
            self.assertIn("translate(-616px,-400px)", body)

    def test_festival_keeps_calendar_treasure(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            root = Path(tmp)
            for name in ("README.md", "README.en.md"):
                (root / name).write_bytes((forest.ROOT / name).read_bytes())
            now = datetime(2027, 7, 15, 20, tzinfo=forest.BEIJING)
            for selected in ("fest", "auto"):
                px.build(root, now, scene=selected)
                cn = (root / "README.md").read_text()
                en = (root / "README.en.md").read_text()
                self.assertIn("treasure/summer.svg", cn)
                self.assertIn("treasure/en-summer.svg", en)
                if selected == "fest":
                    self.assertIn("春节烟花", cn)
                    self.assertIn("Lunar New Year fireworks", en)
                record = json.loads((root / "assets/field/record.json").read_text())
                self.assertEqual(record["seasons"], ["summer"])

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
