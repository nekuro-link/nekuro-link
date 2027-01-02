"""Draw the forest heading and seasonal loot in the profile's pixel font."""

import sys
from pathlib import Path
import xml.etree.ElementTree as ET

from sprites import ART

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "profile")]
import forest  # noqa: E402
import render as r  # noqa: E402

ROOT = forest.ROOT


def begin():
    r.out = []
    r.glyphs = {}


def save(path, w, h, anim=""):
    data = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">'
        "<style>"
        + anim
        + "@media(prefers-reduced-motion:reduce){g{animation:none!important}}</style>"
        "<defs>" + "".join(r.glyphs.values()) + "</defs>" + "".join(r.out) + "</svg>\n"
    )
    ET.fromstring(data)
    path.write_text(data, encoding="utf-8")


def icon(key, x, y, scale=2):
    _, _, drawing, anim = ART[key]
    r.group(x, y, scale)
    r.put(drawing)
    r.end()
    return anim


def forest_heading(path, year, total, dark, mobile, en=False):
    begin()
    sub, gold, edge, accent = (
        ("a4bbcd", "ffda86", "364a5f", "6c8ca1")
        if dark
        else ("576875", "8e5527", "d9c7a7", "996833")
    )
    w = 400 if mobile else 800
    title = "Contribution Forest" if en else "贡献森林"
    info = f"{year} · {total}"
    if not en:
        info += " 次"
    elif not mobile:
        info += " contribution" if total == 1 else " contributions"
    icon("tree", 7, 18)
    size = 1.4 if mobile else 1.5
    start = w - 34 - r.units(info) * size
    title_size = min(1.68 if mobile and en else 2, (start - 70) / r.units(title, 1))
    width = r.word(48, 43, title, gold, title_size, spacing=1)
    edge_x = 62 + width if en else 172
    r.word(start, 41, info, sub, size)
    r.rect(edge_x, 35, max(0, start - edge_x - 12), 2, edge)
    r.star(w - 15, 35, accent, 2)
    save(path, w, 61)


def treasures(en=False):
    prefix = "en-" if en else ""
    dest = ROOT / "assets/treasure"
    dest.mkdir(parents=True, exist_ok=True)
    begin()
    icon("box", 0, 0, 1)
    save(dest / "box.svg", 38, 34)
    for i, (season, (title, msg, color)) in enumerate(forest.TREASURES.items()):
        if en:
            title, msg = forest.TREASURES_EN[season]
        for mobile in (True, False):
            begin()
            w, h = (400, 146) if mobile else (800, 172)
            r.pix(0, 0, w, h, "19263e", 6)
            r.pix(3, 3, w - 6, h - 6, "97754b", 4)
            r.pix(5, 5, w - 10, h - 10, "101c36", 2)
            for x in [11, w - 12]:
                r.rect(x, 12, 1, h - 24, "635947")
                for y in [11, h - 12]:
                    r.rect(11, y, w - 22, 1, "635947")
            for x in [11, w - 12]:
                for y in [11, h - 12]:
                    r.star(x, y, "ffdb82", 2)
            anim = icon(
                "loot" + str(i),
                6 if mobile else 80,
                9 if mobile else 3,
                1.5 if mobile else 2,
            )
            x = 148 if mobile else 280
            r.word(
                x,
                39 if mobile else 54,
                season.title() + " treasure"
                if en
                else "春夏秋冬"[i] + "季限定 · 宝箱奖励",
                "ffce77",
                1.25 if mobile else 1.4,
                spacing=1,
            )
            r.word(x, 70 if mobile else 92, title, color, 1.9 if mobile else 2.25)
            for j, txt in enumerate(r.wrap(msg, 1.32 if mobile else 1.5, w - x - 20)):
                r.word(
                    x,
                    (99 if mobile else 127) + j * 22,
                    txt,
                    "cedff4",
                    1.32 if mobile else 1.5,
                )
            save(
                dest / (prefix + season + ("-sm" if mobile else "") + ".svg"),
                w,
                h,
                anim,
            )


if __name__ == "__main__":
    treasures()
    treasures(en=True)
