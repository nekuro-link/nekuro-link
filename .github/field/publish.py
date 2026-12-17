"""Generate only public, shared images. No click state or visitor tracking."""

import json
import re
from pathlib import Path
from hashlib import sha256
import sys
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "grove"))
import artwork
from artwork import forest, r
import sky

ANIMALS = (
    "它轻轻绕过松枝，在提灯旁等黑猫醒来。",
    "它把松果藏进树洞，转身就忘了是哪一棵。",
    "天刚亮，林间的小路上多了两行浅浅的蹄印。",
    "它替黑猫守夜，听得见远处的虫鸣。",
    "它在雪地里跳了两下，留下一串梅花脚印。",
    "它在晴朗的林间，给黑猫唱了一首歌。",
)
SEASONS = list(forest.TREASURES)


def html_asset(folder, name):
    path = folder / name
    return f"assets/field/{name}?v={sha256(path.read_bytes()).hexdigest()[:12]}"


def panel(folder, season, pet, seen, kept, dark, mobile):
    artwork.begin()
    w = 400 if mobile else 800
    head, fg, sub, edge, box, accent = (
        ("ffda86", "f0f6fc", "a4bbcd", "364a5f", "142135", "88d6ba")
        if dark
        else ("8e5527", "2e353a", "576875", "d9c7a7", "faf6eb", "217163")
    )

    def heading(y, title, count, icon):
        if icon == "paw":
            r.put(sky.image(icon, 7, y, 32, 32))
        else:
            artwork.icon("box", 7, y + 3, 0.83)
        r.word(48, y + 25, title, head, 2, spacing=1)
        x = w - 34 - r.units(count) * 1.44
        r.word(x, y + 23, count, sub, 1.44)
        r.rect(172, y + 17, x - 184, 2, edge)
        r.star(w - 15, y + 17, edge, 2)

    def card(x, y, width, h, label, active, lit):
        r.pix(x, y, width, h, head if active else edge, 5)
        r.pix(x + 2, y + 2, width - 4, h - 4, box, 4)
        r.word(
            x + width / 2,
            y + h - 12,
            label,
            head if active else fg if lit else sub,
            1.35 if mobile else 1.54,
            True,
        )
        if lit:
            r.star(x + width - 12, y + 12, accent, 1.6)
        else:
            r.word(x + width - 13, y + 18, "?", sub, 1.1, True)
        if not lit:
            r.put('<g opacity=".42" filter="url(#gray)">')

    def note(y, key, txt):
        lines = r.wrap(txt, 1.35 if mobile else 1.5, w - 134)
        height = 25 + len(lines) * 22
        r.rect(4, y, w - 8, height, box)
        r.rect(4, y, 3, height, head)
        r.word(19, y + height // 2 + 6, key, head, 1.55)
        for j, t in enumerate(lines):
            r.word(113, y + 30 + j * 22, t, fg, 1.35 if mobile else 1.5)
        return y + height

    r.put(
        '<defs><filter id="gray" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/></filter></defs>'
    )
    heading(20, "动物图鉴", f"已遇见 {len(seen)} / 6", "paw")
    for i, name in enumerate(sky.PETS):
        x = 6 + (i % 3 if mobile else i) * 134 - 1
        y = 68 + (i // 3) * 120 if mobile else 68
        card(x, y, 121, 109, name, i == pet, name in seen)
        r.put(sky.image(f"icon{i}", x + 24, y + 2, 72, 72))
        if name not in seen:
            r.end()
    bottom = note(309 if mobile else 189, sky.PETS[pet], ANIMALS[pet])
    heading(bottom + 20, "四季收藏", f"已收录 {len(kept)} / 4", "box")
    for i, (s, (name, _, _)) in enumerate(forest.TREASURES.items()):
        x = 5 + (w // 4) * i
        y = bottom + 66
        width = w // 4 - 10
        card(x, y, width, 100, name, s == season, s in kept)
        gem = (sky.ART / f"gem{i}.svg").read_text().split(">", 1)[1].split("</svg>")[0]
        r.group(x + width // 2 - 29, y + 7, 2)
        r.put(gem)
        r.end()
        if s not in kept:
            r.end()
    dest = ("night" if dark else "day") + ("-sm" if mobile else "") + ".svg"
    artwork.save(folder / dest, w, bottom + 171)


def replace(text, key, body):
    start = f"<!-- {key} -->"
    end = f"<!-- /{key} -->"
    updated, n = re.subn(
        start + ".*?" + end, lambda _: f"{start}\n{body}\n{end}", text, flags=re.S
    )
    if n != 1:
        raise ValueError("Missing or duplicate " + key + " marker")
    return updated


def build(root, now, season="auto", scene="auto"):
    local = now.astimezone(forest.BEIJING)
    if season == "auto":
        season = forest.season_at(local)
    name = forest.select(local, season, scene)
    if name == "winter-fest":
        season = "winter"
    scene = name.split("-")[-1]
    climate = sky.conditions(local, season, scene)
    phase, weather, pet, (_, fraction, moon) = climate
    folder = root / "assets/field"
    folder.mkdir(exist_ok=True, parents=True)
    source = root / "README.md"
    original = source.read_text()
    record = folder / "record.json"
    history = (
        json.loads(record.read_text())
        if record.exists()
        else {"visitors": [], "seasons": []}
    )
    seen = set(history["visitors"]) | {sky.PETS[pet]}
    kept = set(history["seasons"]) | {season}
    if not seen.issubset(sky.PETS) or not kept.issubset(SEASONS):
        raise ValueError("Unexpected entries in collection")
    record.write_text(
        json.dumps(
            {"visitors": sorted(seen), "seasons": sorted(kept)},
            ensure_ascii=False,
            indent=2,
        )
        + "\n"
    )
    (folder / "banner.svg").write_text(sky.draw(season, scene, climate))
    for mobile in (False, True):
        for dark in (False, True):
            panel(folder, season, pet, seen, kept, dark, mobile)

    def url(key):
        return html_asset(folder, key + ".svg")

    status = f"{'春夏秋冬'[SEASONS.index(season)]}季 · {sky.LABELS[phase]} · {sky.WEATHER[weather]}　　{moon} {fraction:.1%}　　林中访客 · {sky.PETS[pet]}"
    alt = forest.describe(name)
    if scene == "nap" and weather:
        alt = "黑猫趴在石头上打盹。"
    if weather in (3, 4) and scene in ("day", "dawn", "dusk"):
        alt = forest.describe("rain")
    if scene == "night" and moon == "新月":
        alt = "黑猫在灯笼旁仰望星空。"
    banner = f'<p><img src="{url("banner")}" width="100%" alt="{alt}"><br><sub>{status}</sub></p>'
    md = replace(original, "forest", banner)
    album = f"""<picture>
  <source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="{url("night-sm")}">
  <source media="(max-width: 767px)" srcset="{url("day-sm")}">
  <source media="(prefers-color-scheme: dark)" srcset="{url("night")}">
  <img width="100%" src="{url("day")}" alt="动物图鉴已遇见{"、".join(sorted(seen))}。{ANIMALS[pet]}四季收藏已收录{"、".join(forest.TREASURES[s][0] for s in SEASONS if s in kept)}。">
</picture>"""
    md = replace(md, "field", album)
    md = forest.treasure_card(md, season)
    if md != original:
        source.write_text(md)
    print(status, name)


if __name__ == "__main__":
    build(forest.ROOT, datetime.now(forest.BEIJING), *sys.argv[1:])
