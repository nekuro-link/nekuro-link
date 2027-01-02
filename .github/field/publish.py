"""Generate only public, shared images. No click state or visitor tracking."""

import re
from pathlib import Path
from hashlib import sha256
import sys
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import forest
import sky

PETS_EN = ("Red Fox", "Squirrel", "Sika Deer", "Owl", "Snow Hare", "Bluebird")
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
    banner_season = "winter" if name == "winter-fest" else season
    scene = name.split("-")[-1]
    climate = sky.conditions(local, banner_season, scene)
    folder = root / "assets/field"
    folder.mkdir(exist_ok=True, parents=True)
    (folder / "banner.svg").write_text(sky.draw(banner_season, scene, climate))
    for en in (False, True):
        source = root / ("README.en.md" if en else "README.md")
        update_readme(source, folder, banner_season, name, climate, en)


def update_readme(source, folder, season, name, climate, en):
    original = source.read_text()
    scene = name.split("-")[-1]
    phase, weather, pet, (_, fraction, moon) = climate

    version = sha256((folder / "banner.svg").read_bytes()).hexdigest()[:12]
    url = f"assets/field/banner.svg?v={version}"

    if en:
        status = f"{season.title()} · {PHASE_EN[phase]} · {WEATHER_EN[weather]}　　{MOON_EN[moon]} · {fraction:.1%}　　Visitor · {PETS_EN[pet]}"
        alt = SCENES_EN[scene]
        if scene == "play" and season == "winter":
            alt = "A black cat reaches for snowflakes at sunset."
        if weather in (3, 4) and scene in ("day", "dawn", "dusk"):
            alt = SCENES_EN["rain"]
    else:
        status = f"{'冬春夏秋'[forest.SEASONS.index(season)]}季 · {sky.LABELS[phase]} · {sky.WEATHER[weather]}　　{moon} {fraction:.1%}　　林中访客 · {sky.PETS[pet]}"
        alt = forest.describe(name)
        if scene == "nap" and weather:
            alt = "黑猫趴在石头上打盹。"
        if weather in (3, 4) and scene in ("day", "dawn", "dusk"):
            alt = forest.describe("rain")
        if scene == "night" and moon == "新月":
            alt = "黑猫在灯笼旁仰望星空。"
    # Keep each English phrase together on narrow screens. Full-width gaps allow wraps.
    caption = status.replace(" ", "&nbsp;") if en else status
    banner = f'<p><img src="{url}" width="100%" alt="{alt}"><br><sub>{caption}</sub></p>'
    md = replace(original, "forest", banner)
    if md != original:
        source.write_text(md)
    print(status, name)


if __name__ == "__main__":
    build(forest.ROOT, datetime.now(forest.BEIJING), *sys.argv[1:])
