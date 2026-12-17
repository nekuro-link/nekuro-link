"""Non-interactive woodland layers for the public profile."""

from base64 import b64encode
from hashlib import sha256
import math
import breeze
from pathlib import Path
import random
from functools import lru_cache
from astronomy import SearchMoonQuarter, Time, MoonPhase, Illumination, Body

ART = Path(__file__).parent / "art"
WEATHER = ("晴朗", "阴天", "薄雾", "细雨", "雷雨", "飘雪")
PETS = ("赤狐", "松鼠", "梅花鹿", "猫头鹰", "雪兔", "蓝雀")
TIMES = {
    "wake": 0,
    "dawn": 0,
    "day": 1,
    "guest": 1,
    "nap": 1,
    "feed": 1,
    "rain": 1,
    "play": 2,
    "dusk": 2,
    "night": 3,
    "sleep": 3,
    "fest": 3,
    "meteor": 3,
}
PHASE = ("dawn", "day", "dusk", "night")
LABELS = ("清晨", "白天", "黄昏", "夜晚")
PALETTES = {
    "winter": (0, 0, 1, 2, 5, 5, 5),
    "spring": (0, 0, 0, 1, 2, 3, 3),
    "summer": (0, 0, 0, 1, 2, 3, 4),
    "autumn": (0, 0, 0, 1, 2, 2, 3),
}


def roll(key, choices):
    return choices[
        int.from_bytes(sha256(key.encode()).digest()[:4], "big") % len(choices)
    ]


@lru_cache(maxsize=400)
def moon(day):
    t = Time.Make(day.year, day.month, day.day, 13, 0, 0)
    angle = MoonPhase(t)
    lit = Illumination(Body.Moon, t).phase_fraction
    # Give each primary phase to the Beijing date when it actually occurs.
    midnight = t.AddDays(-21 / 24)
    event = SearchMoonQuarter(midnight)
    if event.time.ut < midnight.ut + 1:
        name = ("新月", "上弦月", "满月", "下弦月")[event.quarter]
    else:
        name = ("娥眉月", "盈凸月", "亏凸月", "残月")[int(angle // 90) % 4]
    return angle, lit, name


def conditions(local, season, scene):
    phase = TIMES[scene]
    day = local.date()
    key = f"{day}/{season}/{phase}"
    weather = roll(key, PALETTES[season])
    if scene == "rain":
        weather = 3
    elif scene in ("meteor", "fest", "guest"):
        weather = 0
    elif phase == 3 and weather in (3, 4):
        weather = 1
    elif phase == 0 and weather == 1:
        weather = 2
    if scene == "guest":
        pet = 0
    elif weather == 5:
        pet = 4
    elif phase == 3:
        pet = 3
    elif phase == 0 or weather == 2:
        pet = 2
    elif season == "autumn" or phase == 2:
        pet = 1
    else:
        pet = roll(key + "/animal", [1, 5, 5])
    return phase, weather, pet, moon(day)


def png(key):
    return (
        "data:image/png;base64,"
        + b64encode((ART / (key + ".png")).read_bytes()).decode()
    )


def image(key, x, y, w, h):
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="{png(key)}" style="image-rendering:pixelated"/>'


def moon_pixels(angle, lit, x, y, r):
    a = math.radians(angle)
    paths = {}
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            z = r * r - i * i - j * j
            if z < 0:
                continue
            color = "233c63"
            if math.sin(a) * i - math.cos(a) * math.sqrt(z) > 0:
                color = (
                    "c1d8e0"
                    if z < 1.3 * r
                    else "d8e9e5"
                    if (i * i + 7 * j) % 23 < 2
                    else "fffbd6"
                )
            paths.setdefault(color, []).append(f"M{x + i} {y + j}h1v1h-1Z")
    return "".join(
        f'<path fill="#{color}" d="{"".join(parts)}"/>'
        for color, parts in paths.items()
    )


STYLE = """
@keyframes shaft{0%,100%{opacity:.22;transform:translateX(-1px)}33%{opacity:.8;transform:translateX(1px)}60%{opacity:.03;transform:translateX(2px)}}
@keyframes dapple{0%,100%{opacity:.22}34%{opacity:1;transform:translateX(2px)}63%{opacity:.1;transform:translateX(3px)}}
@keyframes mist{0%,100%{transform:translateX(-12px)}50%{transform:translateX(12px)}}
@keyframes ripple{0%{transform:scale(.15);opacity:0}10%{opacity:.94}84%,100%{transform:scale(1);opacity:0}}
@keyframes roam{0%,100%{transform:translate(0,0)}35%{transform:translate(5px,-3px)}67%{transform:translate(-2px,-5px)}}
@keyframes petX{to{transform:translateX(-768px)}}
@keyframes drift{to{transform:translateX(42px)}}
@keyframes rain{to{transform:translate(43px,190px)}}
@keyframes snow{0%{transform:translate(0,-12px)}40%{transform:translate(12px,66px)}70%{transform:translate(6px,123px)}100%{transform:translate(25px,182px)}}
@keyframes shine{0%,100%{opacity:.08}50%{opacity:.96}}
@keyframes thunder{0%,87%,91%,100%{opacity:0}89%{opacity:.36}}
@keyframes meteor{0%,27%,100%{opacity:0}5%,20%{opacity:1}0%{transform:translate(0,0)}27%,100%{transform:translate(-69px,42px)}}
@media(prefers-reduced-motion:reduce){g,path,rect,ellipse,circle{animation:none!important}}
"""


def sheet(key, x, y, w, h):
    # A single clock, so that the row and column never disagree on a frame boundary.
    anim = "".join(
        f"{i * 100 / 48:.6f}%{{transform:translate({-(i % 8) * w}px,{-(i // 8) * h}px)}}"
        for i in range(48)
    )
    return (
        f"<style>@keyframes flip{key}{{{anim}}}</style>"
        f'<svg x="{x}" y="{y}" width="{w}" height="{h}" overflow="hidden">'
        f'<g style="animation:flip{key} 8s steps(1,end) infinite">'
        + image(key, 0, 0, w * 8, h * 6)
        + "</g></svg>"
    )


def cat_sheet(key):
    if key in ("chase", "play"):
        return sheet(key, 222, 60, 88, 80)
    return sheet(key, 230, 60, 80, 80)


def visitor(pet):
    size = (33, 29, 39, 26, 29, 25)[pet]
    return (
        '<ellipse cx="210" cy="123" rx="10" ry="2" fill="#07101e" opacity=".45"/>'
        f'<svg x="{210 - size // 2}" y="{123 - round(size * 0.9)}" width="{size}" height="{size}" viewBox="0 0 48 48" overflow="hidden">'
        '<g style="animation:petX 2.4s steps(16) infinite">'
        + image(f"pet{pet}", 0, 0, 768, 48)
        + "</g></svg>"
    )


def draw(season, scene, conditions):
    phase, weather, pet, (angle, lit, _) = conditions
    night = phase == 3
    wet = weather in (3, 4)
    R = random.Random(211)
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="320" viewBox="0 0 400 160" shape-rendering="crispEdges">',
        "<style>" + STYLE + "</style>",
        '<defs><radialGradient id="veil"><stop stop-color="#ebf5ff"/><stop offset="1" stop-color="#d1e4ec" stop-opacity="0"/></radialGradient></defs>',
        breeze.forest(season, PHASE[phase], weather),
        breeze.light(phase, weather),
    ]
    put = parts.append
    if night:
        put(
            f'<circle fill="url(#veil)" cx="213" cy="27" r="26" opacity="{lit * 0.52:.3f}"/>'
        )
        put(moon_pixels(angle, lit, 213, 27, 10))
        if scene == "meteor":
            put(
                '<g style="animation:meteor 8s linear infinite" opacity="0"><path stroke="#c5eaff" d="M236 6l18 -11"/><circle cx="236" cy="6" r="1.5" fill="#fffad8"/></g>'
            )
        if scene == "fest":
            for x, y in [(58, 54), (133, 57), (286, 46), (353, 65)]:
                put(
                    f'<path stroke="#753830" d="M{x} 0V{y}"/><ellipse fill="#fe5222" cx="{x}" cy="{y}" rx="9" ry="11"/><ellipse fill="#ff9322" cx="{x}" cy="{y}" rx="5" ry="10"/><path stroke="#ffda57" stroke-width="2" d="M{x - 5} {y - 10}h10M{x - 5} {y + 10}h10m-5 1v6"/>'
                )
            for j, x in enumerate([173, 241, 194, 226]):
                put(
                    f'<g transform="translate({x} {34 + j * 6})"><g style="animation:burst 3.6s linear -{j * 0.9}s infinite">'
                )
                for a in range(24):
                    color = ["ffd76f", "ff917b", "86eaff"][a % 3]
                    put(
                        f'<path transform="rotate({15 * a})" d="M0 14v5" stroke="#{color}"/>'
                    )
                put("</g></g>")
            put(
                "<style>@keyframes burst{0%,33%,100%{opacity:0;transform:scale(.1)}5%{opacity:1}32%{opacity:0;transform:scale(1.1)}}</style>"
            )
    if weather:
        tone = ("", "293958", "cfe4e8", "102342", "102342", "7bafd3")[weather]
        put(
            f'<rect width="400" height="160" fill="#{tone}" opacity="{[0, 0.35, 0.17, 0.42, 0.54, 0.1][weather]}"/>'
        )
        if weather in (1, 2, 3, 4):
            for j in range(10):
                y = 20 + R.randrange(112 if weather == 2 else 35)
                put(
                    f'<ellipse cx="{j * 45 - 20}" cy="{y}" rx="{R.randrange(65, 140)}" ry="15" fill="url(#veil)" opacity="{0.39 if weather == 2 else 0.14}" style="animation:drift {9 + j}s ease-in-out infinite alternate"/>'
                )
    if phase >= 2:
        put(
            '<circle cx="253" cy="119" r="9" fill="url(#veil)" style="animation:shine 2s infinite" fill-opacity=".36"/>'
        )
    key = {
        "wake": "wake",
        "sleep": "sleep",
        "nap": "nap",
        "guest": "nap",
        "play": "play" if season == "winter" else "chase",
        "feed": "eat",
    }.get(scene, "cat")
    if wet and key == "cat":
        key = "rain"
    if wet:
        put(breeze.pools())
    if season in ("spring", "summer") and phase < 2 and not wet and scene != "feed":
        put(sheet("butterflies", 130, 74, 128, 48))
    put(cat_sheet(key))
    put(visitor(pet))
    if phase == 3 or (season == "summer" and not wet):
        if season == "summer":
            put('<g style="animation:roam 8s ease-in-out infinite">')
        for j in range(19):
            x, y = (
                (R.randrange(20, 382), R.randrange(58, 142))
                if season == "summer"
                else (R.randrange(176, 244), R.randrange(2, 49))
            )
            if night and math.hypot(x - 213, y - 27) < 12:
                continue
            color = "fff78a" if y > 50 else "c5ecff"
            put(
                f'<circle cx="{x}" cy="{y}" r="{1 if y > 50 else 0.52}" fill="#{color}" style="animation:shine {2 + j % 5}s infinite -{j / 3:.1f}s"/>'
            )
        if season == "summer":
            put("</g>")
    if weather == 4:
        put(
            '<g opacity="0" style="animation:thunder 11s infinite"><rect width="400" height="160" fill="#c5d6ff" opacity=".55"/><path d="M233 0l-14 21h6l-17 23h8l-15 20" fill="none" stroke="#fff"/></g>'
        )
    if wet or weather == 5 or season in ("spring", "autumn"):
        total = 260 if wet else 300 if weather == 5 else 32
        colors = (
            ("a0d4fa", "a0d4fa", "c8e3ff")
            if wet
            else ("e6fbff", "93bee3", "d9e9ff")
            if season == "winter" or weather == 5
            else ("ffb5c9", "ffdae0", "ec86a4")
            if season == "spring"
            else ("ff9537", "ffbc53", "da5935")
        )
        for j in range(total):
            dur = (
                (0.88 + j % 8 * 0.1)
                if wet
                else (4 + j % 5)
                if weather == 5
                else (8 + j % 9)
            )
            path = "l1 5" if wet else "h1v1" if j % 3 else "h2"
            put(
                f'<path d="M{R.randrange(-28, 445)} -4{path}" stroke="#{R.choice(colors)}" opacity="{0.54 if wet or j % 4 else 0.9}" style="animation:{"rain" if wet else "snow"} {dur:.2f}s linear -{dur * R.random():.3f}s infinite"/>'
            )
    put("</svg>")
    return "\n".join(parts) + "\n"
