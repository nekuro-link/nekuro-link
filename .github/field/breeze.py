"""Compile the layered pixel forest into a self-contained, script-free SVG."""

from functools import lru_cache
import json
import math
from pathlib import Path

ART = Path(__file__).parent / "art" / "wind"
# Values follow sky.WEATHER. Larger storms carry a faster, stronger gust.
WIND = (1.0, 1.09, 0.80, 1.22, 1.55, 1.10)
CYCLE = (8.0, 7.6, 9.4, 7.0, 5.8, 8.4)
FLEX = {"crown": 1, "back": 0.57, "brush": 0.40, "fir": 0.70}


def strength(season, weather):
    return WIND[weather] * (0.82 if season == "winter" else 1)


def offset(t, kind, variation, force):
    # Positive time advances the same gust from the left edge to the right.
    # The short harmonics vary by branch while the gust is shared.
    phi = (variation - 2) * 0.29
    phase = math.tau * t
    gust = math.exp(-((((t - 0.24 + 0.5) % 1 - 0.5) / 0.083) ** 2))
    recoil = math.exp(-((((t - 0.41 + 0.5) % 1 - 0.5) / 0.062) ** 2))
    amp = force * FLEX[kind]
    dx = amp * (
        1.00 * math.sin(2 * phase - 1.29 + phi)
        + 0.34 * math.sin(3 * phase + 2 * phi)
        + 2.22 * gust
        - 0.42 * recoil
        + 0.19
    )
    dy = amp * (
        0.69 * math.cos(2 * phase + phi)
        + 0.17 * math.sin(4 * phase + phi)
        + 0.99 * gust
    )
    return round(dx), round(dy)


def frames(kind, variant, force):
    points = []
    prev = None
    for i in range(100):
        pos = offset(i / 100, kind, variant, force)
        if pos != prev:
            points.append(f"{i}%{{transform:translate({pos[0]}px,{pos[1]}px)}}")
            prev = pos
    points.append(points[0].replace("0%", "100%", 1))
    return "".join(points)


@lru_cache(maxsize=16)
def read_layers(key):
    return json.loads((ART / (key + ".json")).read_text())


def forest(season, phase, weather):
    cycle = CYCLE[weather]
    styles = {}
    parts = []
    for x, y, w, h, data, png in read_layers(season + phase):
        if data:
            kind, c, f = data
            variant = min(4, int(f * 5))
            name = f"wind{kind}{variant}"
            if name not in styles:
                styles[name] = (
                    "@keyframes "
                    + name
                    + "{"
                    + frames(kind, variant, strength(season, weather))
                    + "}"
                )
            delay = (
                0.36 * c / 400
                + 0.023 * (f - 0.5)
                + (0.016 * y / 160 if kind == "fir" else 0)
                - 1
            ) * cycle
            parts.append(
                f'<g class="{kind}" style="animation:{name} {cycle}s steps(1,end) {delay:.4f}s infinite">'
            )
        parts.append(
            f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/png;base64,{png}" style="image-rendering:pixelated"/>'
        )
        if data:
            parts.append("</g>")
    return "<style>" + "".join(styles.values()) + "</style>" + "".join(parts)


def light(phase, weather):
    # Broken light through the moving canopy. Keep the glade and the lamp
    # anchored; only the individual patches of sunlight change with the wind.
    result = []
    if weather in (0, 1, 2, 5):
        color = ("ffe4b2", "fff4c4", "ffbd74", "a4d9ff")[phase]
        opacity = (0.13, 0.13, 0.13, 0.06)[phase] * (1, 0.43, 0.51, 0, 0, 0.68)[weather]
        result.append(f'<g opacity="{opacity:.3f}" fill="#{color}">')
        for i, (x, w) in enumerate(
            [(200, 4), (211, 7), (222, 3), (234, 12), (252, 4), (265, 7)]
        ):
            result.append(
                f'<path d="M{x} 12h{w}l-61 83h-{w + 5}Z" style="animation:shaft {CYCLE[weather]}s ease-in-out {-7 + i * 0.36}s infinite"/>'
            )
        for i in range(43):
            x = 135 + (i * 53) % 130
            y = 85 + (i * 23) % 64
            width = 4 + i % 7
            result.append(
                f'<path d="M{x} {y}h{width}v1h2v1h-{width + 3}v-1h1Z" style="animation:dapple {CYCLE[weather]}s ease-in-out {-7 + x * 0.007 + (i % 4) * 0.31:.2f}s infinite"/>'
            )
        result.append("</g>")
    if phase == 0:
        result.append(
            '<ellipse cx="200" cy="88" rx="119" ry="12" fill="url(#veil)" opacity=".26" style="animation:mist 8s ease-in-out infinite"/>'
        )
    return "".join(result)


def pools():
    parts = []
    for i, (x, y, w) in enumerate(
        [(170, 152, 13), (150, 127, 8), (159, 116, 6), (215, 95, 4), (185, 156, 7)]
    ):
        parts.append(
            f'<g transform="translate({x} {y})"><ellipse rx="{w}" ry="2" fill="#374f64" opacity=".84"/><path d="M{-w + 2} 0h{w + 2}" stroke="#819fab"/><g opacity="0" style="animation:ripple {1.2 + i * 0.12}s linear {-i * 0.37}s infinite"><ellipse rx="{w - 2}" ry="2" stroke="#c4e8f9" fill="none"/></g></g>'
        )
    return "".join(parts)
