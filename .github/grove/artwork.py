"""Draw the achievement shelf, forest heading and seasonal loot in the profile's pixel font."""

import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

from sprites import ART

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "profile")]
import forest  # noqa: E402
import render as r  # noqa: E402

ROOT = forest.ROOT
BADGES = {
    "first": ("初入森林", "创建公开仓库"),
    "moon": ("月下旅人", "深夜提交"),
    "cat": ("黑猫之友", "投喂彩蛋上线"),
    "star": ("摘星者", "收获首颗星"),
    "week": ("七日同行", "连续贡献 7 天"),
    "hundred": ("森林守护", "年贡献 100 次"),
}


BADGES_EN = {
    "first": ("Trailhead", "Public repo"),
    "moon": ("Night Owl", "Late-night commit"),
    "cat": ("Cat Friend", "Treats enabled"),
    "star": ("Stargazer", "First star"),
    "week": ("On a Roll", "7-day streak"),
    "hundred": ("Guardian", "100 contributions/year"),
}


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


def icon(key, x, y, scale=2, grey=False):
    _, _, drawing, anim = ART[key]
    if grey:

        def muted(m):
            shade = round(sum(bytes.fromhex(m[1])) / 3)
            return "#" + ("%02x" % shade) * 3

        drawing = re.sub("#([0-9a-f]{6})", muted, drawing)
    r.group(x, y, scale, 'opacity=".49"' if grey else "")
    r.put(drawing)
    r.end()
    return anim


def shelf(path, unlocked, year, total, dark, mobile, en=False):
    begin()
    fg, sub, gold, edge, accent, bg = (
        ("f0f6fc", "a4bbcd", "ffda86", "364a5f", "6c8ca1", "0d1117")
        if dark
        else ("2e353a", "576875", "8e5527", "d9c7a7", "996833", "ffffff")
    )
    w = 400 if mobile else 800

    def heading(y, img, title, info):
        icon(img, 7, y)
        width = r.word(48, y + 25, title, gold, 1.68 if mobile and en else 2, spacing=1)
        edge_x = 62 + width if en else 172
        size = 1.4 if mobile else 1.5
        start = w - 34 - r.units(info) * size
        r.word(start, y + 23, info, sub, size)
        r.rect(edge_x, y + 17, max(0, start - edge_x - 12), 2, edge)
        r.star(w - 15, y + 17, accent, 2)

    if en:
        heading(18, "cup", "Pixel Achievements", f"{len(unlocked)} / 6")
    else:
        heading(18, "cup", "像素成就", f"已解锁 {len(unlocked)} / 6")
    cols = 3 if mobile else 6
    for i, key in enumerate(BADGES):
        label, desc = (BADGES_EN if en else BADGES)[key]
        x = round(w * ((i % cols) + 0.5) / cols)
        y = 66 + (i // cols) * 141
        locked = key not in unlocked
        icon("badge" + str(i), x - 35, y, grey=locked)
        if locked:
            r.group(x + 19, y + 46, 2)
            r.rect(-1, -1, 11, 12, bg)
            r.put(
                f'<path fill="#{sub}" fill-rule="evenodd" d="M1 4V1h1V0h5v1h1v3h1v6H0V4zM3 2v2h3V2zM4 6v2h1V6z"/>'
            )
            r.end()
        r.word(x, y + 92, label, sub if locked else fg, 1.55, True)
        if en and r.units(desc) * 1.25 > 125:
            for j, line in enumerate(r.wrap(desc, 1.18, 120)):
                r.word(x, y + 111 + 17 * j, line, sub, 1.18, True)
        else:
            r.word(x, y + 116, desc, sub, 1.25, True)
    y = 216 + (141 if mobile else 0)
    if en:
        info = f"{year} · {total}"
        if not mobile:
            info += " contribution" if total == 1 else " contributions"
        heading(y, "tree", "Contribution Forest", info)
    else:
        heading(y, "tree", "贡献森林", f"{year} · {total} 次")
    save(path, w, y + 43)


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
