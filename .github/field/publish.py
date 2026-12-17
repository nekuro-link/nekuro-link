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
PETS_EN = ("Red Fox", "Squirrel", "Sika Deer", "Owl", "Snow Hare", "Bluebird")
ANIMALS_EN = (
    "The fox slips past the pines and waits for the cat to wake up.",
    "It hid a pine cone in a tree, then forgot which one.",
    "Two rows of tiny hoofprints appeared on the trail at dawn.",
    "The owl listens for crickets while the cat sleeps.",
    "Two hops left tiny paw prints in the snow.",
    "The bluebird sang a song for the cat in the sunshine.",
)
WEATHER_EN = ("Clear", "Cloudy", "Mist", "Drizzle", "Thunderstorm", "Snow")
PHASE_EN = ("Dawn", "Daytime", "Dusk", "Night")
MOON_EN = {
    "新月": "New moon",
    "娥眉月": "Waxing crescent",
    "上弦月": "First quarter",
    "盈凸月": "Waxing gibbous",
    "满月": "Full moon",
    "亏凸月": "Waning gibbous",
    "下弦月": "Last quarter",
    "残月": "Waning crescent",
}
SCENES_EN = {
    "dawn": "A black cat looks down a forest trail at dawn.",
    "wake": "A black cat stretches in the morning light.",
    "day": "A black cat watches the trail from a rock.",
    "nap": "A black cat naps on a rock.",
    "guest": "A fox tiptoes up to the sleeping cat.",
    "dusk": "A black cat sits by a lantern at dusk.",
    "play": "A black cat chases a butterfly at sunset.",
    "night": "A black cat watches the night sky by a lantern.",
    "meteor": "A shooting star streaks past the cat and its lantern.",
    "sleep": "A black cat sleeps beside a lantern.",
    "rain": "A black cat shelters under a leaf in the rain.",
    "fest": "A black cat watches Lunar New Year fireworks in the snow.",
    "feed": "A black cat hugs a fish as hearts float up.",
}
SEASONS = list(forest.TREASURES)


def html_asset(folder, name):
    path = folder / name
    return f"assets/field/{name}?v={sha256(path.read_bytes()).hexdigest()[:12]}"


def panel(folder, season, pet, seen, kept, dark, mobile, en=False):
    pets = PETS_EN if en else sky.PETS
    stories = ANIMALS_EN if en else ANIMALS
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
        width = r.word(48, y + 25, title, head, 1.68 if en and mobile else 2, spacing=1)
        edge_x = 62 + width if en else 172
        x = w - 34 - r.units(count) * 1.44
        r.word(x, y + 23, count, sub, 1.44)
        r.rect(edge_x, y + 17, x - edge_x - 12, 2, edge)
        r.star(w - 15, y + 17, edge, 2)

    def card(x, y, width, h, label, active, lit):
        r.pix(x, y, width, h, head if active else edge, 5)
        r.pix(x + 2, y + 2, width - 4, h - 4, box, 4)
        r.word(
            x + width / 2,
            y + h - 12,
            label,
            head if active else fg if lit else sub,
            min(1.35 if mobile else 1.54, (width - 12) / r.units(label)),
            True,
        )
        if lit:
            r.star(x + width - 12, y + 12, accent, 1.6)
        else:
            r.word(x + width - 13, y + 18, "?", sub, 1.1, True)
        if not lit:
            r.put('<g opacity=".42" filter="url(#gray)">')

    def note(y, key, txt):
        left = 137 if en else 113
        lines = r.wrap(txt, 1.35 if mobile else 1.5, w - left - (20 if en else 21))
        height = 25 + len(lines) * 22
        r.rect(4, y, w - 8, height, box)
        r.rect(4, y, 3, height, head)
        if en:
            r.rect(117, y + 12, 2, height - 24, edge)
        r.word(17 if en else 19, y + height // 2 + 6, key, head, 1.55)
        for j, t in enumerate(lines):
            r.word(left, y + 30 + j * 22, t, fg, 1.35 if mobile else 1.5)
        return y + height

    r.put(
        '<defs><filter id="gray" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/></filter></defs>'
    )
    heading(
        20,
        "Wildlife Guide" if en else "动物图鉴",
        ("" if en else "已遇见 ") + f"{len(seen)} / 6",
        "paw",
    )
    for i, name in enumerate(sky.PETS):
        x = 6 + (i % 3 if mobile else i) * 134 - 1
        y = 68 + (i // 3) * 120 if mobile else 68
        card(x, y, 121, 109, pets[i], i == pet, name in seen)
        r.put(sky.image(f"icon{i}", x + 24, y + 2, 72, 72))
        if name not in seen:
            r.end()
    bottom = note(309 if mobile else 189, pets[pet], stories[pet])
    heading(
        bottom + 20,
        "Seasonal Collection" if en else "四季收藏",
        ("" if en else "已收录 ") + f"{len(kept)} / 4",
        "box",
    )
    for i, (s, (name, _, _)) in enumerate(forest.TREASURES.items()):
        x = 5 + (w // 4) * i
        y = bottom + 66
        width = w // 4 - 10
        card(
            x,
            y,
            width,
            100,
            forest.TREASURES_EN[s][0] if en else name,
            s == season,
            s in kept,
        )
        gem = (sky.ART / f"gem{i}.svg").read_text().split(">", 1)[1].split("</svg>")[0]
        r.group(x + width // 2 - 29, y + 7, 2)
        r.put(gem)
        r.end()
        if s not in kept:
            r.end()
    dest = (
        ("en-" if en else "")
        + ("night" if dark else "day")
        + ("-sm" if mobile else "")
        + ".svg"
    )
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
    # Festival art is always snowy. Only the date or an explicit season
    # selection should change the treasure and the persistent collection.
    banner_season = "winter" if name == "winter-fest" else season
    scene = name.split("-")[-1]
    climate = sky.conditions(local, banner_season, scene)
    pet = climate[2]
    folder = root / "assets/field"
    folder.mkdir(exist_ok=True, parents=True)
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
    (folder / "banner.svg").write_text(sky.draw(banner_season, scene, climate))
    for en in (False, True):
        source = root / ("README.en.md" if en else "README.md")
        for mobile in (False, True):
            for dark in (False, True):
                panel(folder, season, pet, seen, kept, dark, mobile, en)
        update_readme(
            source, folder, banner_season, name, climate, seen, kept, en, season
        )


def update_readme(
    source, folder, season, name, climate, seen, kept, en, collection_season=None
):
    original = source.read_text()
    scene = name.split("-")[-1]
    phase, weather, pet, (_, fraction, moon) = climate

    def url(key):
        prefix = "en-" if en and key != "banner" else ""
        return html_asset(folder, prefix + key + ".svg")

    if en:
        status = f"{season.title()} · {PHASE_EN[phase]} · {WEATHER_EN[weather]}　　{MOON_EN[moon]} · {fraction:.1%}　　Visitor · {PETS_EN[pet]}"
        alt = SCENES_EN[scene]
        if scene == "play" and season == "winter":
            alt = "A black cat reaches for snowflakes at sunset."
        if weather in (3, 4) and scene in ("day", "dawn", "dusk"):
            alt = SCENES_EN["rain"]
        animals = ", ".join(PETS_EN[i] for i, key in enumerate(sky.PETS) if key in seen)
        prizes = ", ".join(forest.TREASURES_EN[s][0] for s in SEASONS if s in kept)
        guide = f"Wildlife Guide. {animals}. {ANIMALS_EN[pet]} Seasonal Collection. {prizes}."
    else:
        status = f"{'春夏秋冬'[SEASONS.index(season)]}季 · {sky.LABELS[phase]} · {sky.WEATHER[weather]}　　{moon} {fraction:.1%}　　林中访客 · {sky.PETS[pet]}"
        alt = forest.describe(name)
        if scene == "nap" and weather:
            alt = "黑猫趴在石头上打盹。"
        if weather in (3, 4) and scene in ("day", "dawn", "dusk"):
            alt = forest.describe("rain")
        if scene == "night" and moon == "新月":
            alt = "黑猫在灯笼旁仰望星空。"
        animals = "、".join(sorted(seen))
        prizes = "、".join(forest.TREASURES[s][0] for s in SEASONS if s in kept)
        guide = f"动物图鉴已遇见{animals}。{ANIMALS[pet]}四季收藏已收录{prizes}。"
    # Keep each English phrase together on narrow screens. Full-width gaps allow wraps.
    caption = status.replace(" ", "&nbsp;") if en else status
    banner = f'<p><img src="{url("banner")}" width="100%" alt="{alt}"><br><sub>{caption}</sub></p>'
    md = replace(original, "forest", banner)
    album = f"""<picture>
  <source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="{url("night-sm")}">
  <source media="(max-width: 767px)" srcset="{url("day-sm")}">
  <source media="(prefers-color-scheme: dark)" srcset="{url("night")}">
  <img width="100%" src="{url("day")}" alt="{guide}">
</picture>"""
    md = replace(md, "field", album)
    md = forest.treasure_card(md, collection_season or season, en)
    if md != original:
        source.write_text(md)
    print(status, name)


if __name__ == "__main__":
    build(forest.ROOT, datetime.now(forest.BEIJING), *sys.argv[1:])
