"""Check both languages, synchronized content and the README picture sources."""

import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

import render as r


class ProfileTests(unittest.TestCase):
    def test_languages(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets/profile").mkdir(parents=True)
            (root / ".github/profile").mkdir(parents=True)
            for name in (
                "README.md",
                "README.en.md",
                ".github/profile/translations.json",
            ):
                (root / name).write_bytes((r.ROOT / name).read_bytes())
            config = (r.ROOT / "profile.yml").read_text()
            config = r.yaml.safe_load(config)
            config["skills"].append("OpenCV")
            (root / "profile.yml").write_text(
                r.yaml.safe_dump(config, allow_unicode=True)
            )
            with patch.object(r, "ROOT", root):
                for en in (False, True):
                    r.publish(en)
                    readme = root / ("README.en.md" if en else "README.md")
                    md = readme.read_text()
                    self.assertIn("OpenCV", md)
                    self.assertIn("en1.svg" if en else "zh1.svg", md)
                    self.assertIn('href="https://github.com/nekuro-link"', md)
                    self.assertIn('/main/README.en.md"', md)
                    self.assertIn(r.html.escape(r.load_config(en)["intro"][0]), md)
                    for section in ("profile", "grove", "field", "treat"):
                        tag = next(
                            t
                            for t in re.findall(r"<picture>.*?</picture>", md, re.S)
                            if "assets/" + section + "/" in t and "night-sm" in t
                        )
                        sources = ET.fromstring(
                            re.sub(r"(<(?:img|source) [^>]*?)>", r"\1/>", tag)
                        )
                        items = [s.attrib for s in sources]
                        for small in (False, True):
                            for dark in (False, True):
                                chosen = next(
                                    i
                                    for i in items
                                    if matches(i.get("media", ""), small, dark)
                                )
                                key = "en-" if en else ""
                                key += "night" if dark else "day"
                                key += "-sm.svg" if small else ".svg"
                                url = chosen.get("srcset", chosen.get("src")).split(
                                    "?"
                                )[0]
                                self.assertEqual(url, f"assets/{section}/{key}")
                                if section == "profile":
                                    ET.parse(root / url)
                    r.publish(en)
                    self.assertEqual(readme.read_text(), md)


def matches(media, small, dark):
    return not (
        ("max-width" in media and not small)
        or ("dark" in media and not dark)
        or ("light" in media and dark)
    )


if __name__ == "__main__":
    unittest.main()
