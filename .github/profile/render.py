"""Render both themes and both screen sizes from the public profile.yml."""

from pathlib import Path
import base64
import json
import hashlib
import html
import random
import math
import re
import sys
import xml.etree.ElementTree as ET
import yaml
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ft = TTFont(HERE / "font/fusion-pixel-12px-proportional-zh_hans.ttf")
cm = ft.getBestCmap()
gs = ft.getGlyphSet()
ICONS = {
    "camera": "cam",
    "monitor": "screen",
    "book": "book",
    "map": "map",
    "bag": "bag",
    "cam": "cam",
    "screen": "screen",
}


class ProfileLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(node.value) != len(result):
            raise ValueError(
                f"第 {node.start_mark.line + 1} 行附近有重复的字段，请检查缩进。"
            )
        return result


def text(value, key):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} 需要非空文本，请把内容放在英文双引号内。")
    value = " ".join(value.split())
    missing = sorted({c for c in value if ord(c) not in cm})
    if missing:
        raise ValueError(f"{key} 中的字符不受像素字体支持，请替换 {missing}")
    return value


def fields(value, keys, where):
    if not isinstance(value, dict):
        raise ValueError(f"{where} 应填写字段和值，请检查缩进。")
    for key in value:
        if key not in keys:
            raise ValueError(f"{where} 中未知字段 {key!r}，可用字段为 {keys}")


def load_config(en=False):
    cfg = yaml.load(
        (ROOT / "profile.yml").read_text(encoding="utf8"), Loader=ProfileLoader
    )
    fields(cfg, ["name", "intro", "intro_en", "projects", "skills"], "profile.yml")
    if en:
        cfg["intro"] = cfg.get("intro_en", cfg.get("intro"))
    cfg["name"] = text(cfg.get("name"), "name")
    if isinstance(cfg.get("intro"), str):
        cfg["intro"] = cfg["intro"].strip().splitlines()
    for key in ["intro", "projects", "skills"]:
        if not isinstance(cfg.get(key), list):
            raise ValueError(f"{key} 应填写列表，每项前加短横线和空格。")
    if not cfg["intro"]:
        raise ValueError("intro 需要至少一行简介。")
    for key in ("intro", "skills"):
        cfg[key] = [text(v, f"{key} 第 {i} 项") for i, v in enumerate(cfg[key], 1)]
    records = []
    for i, p in enumerate(cfg["projects"], 1):
        key = f"projects 第 {i} 项"
        fields(p, ["title", "icon", "description", "title_en", "description_en"], key)
        if en:
            for field in ("title", "description"):
                if field + "_en" in p:
                    p[field] = p[field + "_en"]
        ic = text(p.get("icon", "book"), key + ".icon")
        if ic not in ICONS:
            raise ValueError(f"{key}.icon 请使用 map、camera、monitor、book 或 bag。")
        records.append(
            (
                ICONS[ic],
                text(p.get("title"), key + ".title"),
                text(p.get("description"), key + ".description"),
            )
        )
    cfg["projects"] = records
    return cfg


def units(s, spacing=0):
    return sum(ft["hmtx"][cm[ord(c)]][0] // 100 + spacing for c in s) - spacing - 1


def fit(s, size, available, minimum, field, spacing=0):
    actual = min(size, available / max(1, units(s, spacing)))
    if actual < minimum:
        raise ValueError(f"{field} “{s}” 太长，请缩短。")
    return actual


def wrap(s, size, available):
    # Keep Latin identifiers intact whenever possible. Prefer a Chinese clause boundary.
    lines = []
    while units(s) * size > available:
        limit = 0
        for i, c in enumerate(s):
            if (limit + ft["hmtx"][cm[ord(c)]][0] // 100 - 1) * size > available:
                break
            limit += ft["hmtx"][cm[ord(c)]][0] // 100
        cut = i
        for j in range(i, max(1, i // 2), -1):
            if s[j - 1] in "，。；！？、":
                cut = j
                break
        else:
            for j in range(i, 0, -1):
                if s[j] in "，。；！？、：）】,.!?":
                    continue
                if not (
                    s[j - 1].isascii()
                    and s[j].isascii()
                    and not s[j - 1].isspace()
                    and not s[j].isspace()
                ):
                    cut = j
                    break
        lines.append(s[:cut].rstrip())
        s = s[cut:].lstrip()
    return lines + [s]


def put(s):
    out.append(s)


def rect(x, y, w, h, c):
    if w > 0 and h > 0:
        put(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#{c}"/>')


def group(x, y, z=1, att=""):
    put(f'<g transform="translate({x} {y}) scale({z})" {att}>')


def end():
    put("</g>")


def pix(x, y, w, h, c, r=2):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)


def sprite(x, y, pal, rows, z=1):
    group(x, y, z)
    for b, row in enumerate(rows.strip().splitlines()):
        for a, k in enumerate(row):
            if k in pal:
                rect(a, b, 1, 1, pal[k])
    end()


def word(x, y, s, c, size=2, center=False, spacing=0):
    widths = [ft["hmtx"][cm[ord(char)]][0] // 100 + spacing for char in s]
    width = (sum(widths) - spacing - 1) * size
    if center:
        x -= width / 2
    group(x, y, size, 'shape-rendering="geometricPrecision"' if size < 1.98 else "")
    n = 0
    for char, w in zip(s, widths):
        k = cm[ord(char)]
        pen = SVGPathPen(gs)
        gs[k].draw(pen)
        if char not in glyphs:
            glyphs[char] = f'<path id="p{ord(char)}" d="{pen.getCommands()}"/>'
        put(
            f'<use href="#p{ord(char)}" transform="translate({n},0) scale(.01,-.01)" fill="#{c}"/>'
        )
        n += w
    end()
    return width


def star(x, y, c, z=1):
    group(x, y, z)
    rect(-2, 0, 5, 1, c)
    rect(0, -2, 1, 5, c)
    end()


def cat(x, y, z):
    group(x, y, z)
    # ink, fur, lit side, lining
    i, f, b, h = "070e21", "141b30", "202d49", "495781"
    g, v, o = "ffe274", "fff5c3", "f79539"
    r, t, d = "f04b39", "ff8050", "9b2635"
    # tail and shoulders
    pix(27, 31, 11, 5, i)
    pix(33, 26, 7, 9, i)
    pix(32, 25, 6, 5, i)
    rect(34, 26, 3, 1, h)
    rect(35, 28, 3, 4, b)
    pix(7, 24, 23, 16, i, 3)
    pix(9, 25, 19, 12, b, 2)
    rect(11, 29, 15, 6, f)
    for a in [8, 21]:
        pix(a, 33, 7, 4, i, 1)
        rect(a + 1, 33, 5, 2, b)
        rect(a + 1, 34, 2, 1, h)
    # ears
    for j in range(2):
        group(0 if not j else 37, 0, 1 if not j else "1")
        if j:
            put('<g transform="scale(-1 1)">')
        for k in range(11):
            xx = 5 - k // 4
            rect(xx, k + 1, 3 + k, 1, i)
            rect(xx + 1, k + 2, 2 + k, 1, b)
            if k < 9:
                rect(xx + 1, k + 2, 1, 1, h)
            if k > 2:
                rect(xx + 3, k + 2, k - 1, 1, "b85663" if k < 7 else "7e4158")
        if j:
            end()
        end()
    pix(4, 8, 29, 18, i, 3)
    pix(3, 11, 31, 12, i)
    pix(7, 7, 23, 20, i)
    rect(11, 6, 15, 3, i)
    pix(5, 9, 27, 16, f, 3)
    pix(4, 12, 29, 10, f)
    rect(9, 8, 19, 2, b)
    rect(12, 7, 13, 1, b)
    rect(8, 10, 4, 1, b)
    rect(6, 11, 3, 2, b)
    rect(5, 13, 1, 5, b)
    rect(11, 8, 7, 1, h)
    rect(8, 9, 4, 1, h)
    for a in (9, 23):
        put(
            f'<g style="transform-origin:{a + 2.5}px 18px;animation:blink 5.4s infinite">'
        )
        pix(a - 1, 14, 7, 8, i, 1)
        pix(a, 14, 5, 7, g, 1)
        rect(a + 2, 14, 2, 6, i)
        rect(a, 15, 2, 2, v)
        rect(a + 1, 20, 3, 1, o)
        end()
    for a in [6, 26]:
        rect(a, 21, 4, 1, "a45b64")
    for a in [0, 31]:
        rect(a, 19, 6, 1, h)
        rect(a + 1, 22, 4, 1, h)
    rect(17, 21, 3, 1, "f4a896")
    rect(18, 22, 1, 1, "eba491")
    rect(16, 23, 2, 1, "b9b1b0")
    rect(19, 23, 2, 1, "b9b1b0")
    # scarf
    pix(7, 25, 23, 6, i, 1)
    rect(9, 26, 19, 4, d)
    rect(9, 26, 16, 2, r)
    rect(10, 26, 11, 1, t)
    rect(15, 28, 10, 1, r)
    for j in range(13):
        a = 24 + j
        y0 = 26 + round(1.5 * math.sin(0.4 * j))
        rect(a, y0, 1, 5, d)
        rect(a, y0, 1, 3, r)
        rect(a, y0, 1, 1, t)
    pix(22, 25, 6, 6, d, 1)
    rect(23, 26, 4, 3, r)
    rect(23, 26, 3, 1, t)
    rect(24, 30, 4, 4, d)
    rect(25, 30, 3, 3, r)
    rect(25, 34, 2, 1, t)
    end()


# Local 24 × 24 silhouettes keep new skills independent of external image hosts.
def icon_key(value):
    return re.sub(
        r"[\s_./-]+", "", value.casefold().replace("+", "plus").replace("#", "sharp")
    )


HANDMADE = {icon_key(k): k for k in ("C++", "Python", "Linux", "ROS", "Qt", "PX4")}
BRANDS = json.loads((HERE / "icons/brands.json").read_text(encoding="utf8"))
LOOKUP = {icon_key(v[0]): k for k, v in BRANDS.items()}
LOOKUP.update({icon_key(k): k for k in BRANDS})
ALIASES = {
    "docker": "@docker",
    "csharp": "@csharp",
    "matlab": "@matlab",
    "vscode": "@vscode",
    "visualstudiocode": "@vscode",
    "java": "@java",
    "gazebosim": "@cube",
    "pcl": "@radar",
    "orbslam": "@radar",
    "orbslam3": "@radar",
    "pointlio": "@radar",
    "无人机": "@drone",
    "rk3588": "@chip",
    "cpp": "cplusplus",
    "py": "python",
    "opencvpython": "opencv",
    "cv2": "opencv",
    "ros1": "ros",
    "ros2": "ros",
    "rosnoetic": "ros",
    "ros2humble": "ros",
    "ros2jazzy": "ros",
    "qt5": "qt",
    "qt6": "qt",
    "js": "javascript",
    "ts": "typescript",
    "node": "nodedotjs",
    "vue": "vuedotjs",
    "reactjs": "react",
    "rpi": "raspberrypi",
    "cuda": "nvidia",
    "tensorrt": "nvidia",
    "jetson": "nvidia",
    "jetsonnano": "nvidia",
    "esp32": "espressif",
    "esp8266": "espressif",
    "espidf": "espressif",
    "stm32": "@chip",
    "freertos": "@chip",
    "mcu": "@chip",
    "嵌入式": "@chip",
    "gazebo": "@cube",
    "rviz": "@cube",
    "rviz2": "@cube",
    "slam": "@radar",
    "lidar": "@radar",
    "fastlio": "@radar",
    "fastlio2": "@radar",
    "激光雷达": "@radar",
    "mavros": "@drone",
    "mavlink": "@drone",
}


def match_icon(name):
    k = icon_key(name)
    if re.fullmatch(r"stm32[a-z0-9]+", k):
        return "@chip"
    if re.fullmatch(r"yolov?\d+[nslmx]?", k):
        return "yolo"
    if re.fullmatch(r"python[23]\d*|cpp\d+|cplusplus\d+|opencv\d+|qt[56]\d+", k):
        k = re.sub(r"\d+$", "", k)
    k = ALIASES.get(k, k)
    if k.startswith("@") and k in ALIASES.values():
        return k
    if k in HANDMADE:
        return HANDMADE[k]
    return LOOKUP.get(k, "@robot")


def tint(color, other, percent):
    return "".join(
        f"{(a * (100 - percent) + b * percent) // 100:02x}"
        for a, b in zip(bytes.fromhex(color), bytes.fromhex(other))
    )


def brand_icon(key):
    _, color, bits = BRANDS[key]
    raw = base64.b64decode(bits, validate=True)

    def shade(color):
        r, g, b = bytes.fromhex(color)
        return (r * 2126 + g * 7152 + b * 722) / 10000

    def visible(c):
        if dark and shade(c) < 135:
            return tint(c, "ffffff", round(100 * (140 - shade(c)) / (255 - shade(c))))
        if not dark and shade(c) > 142:
            return tint(c, "000000", round(100 * (1 - 142 / shade(c))))
        return c

    color = {"docker": "2596eb", "yolo": "815add", "ultralytics": "815add"}.get(
        key, color
    )
    # Draw each contiguous band as a single path. No third-party XML in the output.
    paths = {}
    for y in range(24):
        row = int.from_bytes(raw[y * 3 : y * 3 + 3], "big")
        for run in re.finditer("1+", f"{row:024b}"):
            x = run.start()
            c = color
            if key == "opencv":
                c = "f34649" if y < 11 else ("52c759" if x < 12 else "417ff5")
            c = visible(c)
            if y < 7:
                c = tint(c, "ffffff", 15)
            elif y > 16:
                c = tint(c, "000000", 12)
            paths.setdefault(c, []).append(f"M{x} {y}h{len(run[0])}v1H{x}Z")
    for c, commands in paths.items():
        put(f'<path fill="#{c}" d="{"".join(commands)}"/>')


def themed_icon(key, name):
    if key == "@docker":
        for line, count in enumerate([1, 3, 5]):
            for col in range(count):
                x = [9, 5, 1][line] + 4 * col
                rect(x, 2 + line * 3, 3, 2, "52bdfa" if line != 1 else "218fd6")
        pix(1, 11, 18, 7, "178ed5", 2)
        pix(3, 14, 13, 6, "178ed5", 2)
        rect(5, 18, 8, 2, "196fae")
        rect(2, 12, 15, 1, "55c9ff")
        rect(6, 14, 2, 2, "ffffff")
        rect(17, 10, 4, 3, "218fd6")
        rect(18, 7, 2, 4, "218fd6")
        rect(20, 9, 4, 2, "218fd6")
        rect(20, 11, 2, 1, "218fd6")
    elif key == "@matlab":
        for x in range(23):
            y = round(15 - 6 * x / 13) if x < 13 else round(3 + (x - 16) ** 2 * 0.36)
            h = round(15 + 7 * x / 22)
            if x < 13:
                y -= max(0, x - 9)
            y = min(h - 1, y)
            rect(x, y, 1, h - y, "347dbb" if x < 10 else "c83a22")
            rect(x, y, 1, max(1, (h - y) // 2), "4abede" if x < 10 else "fe9623")
            if x > 11:
                rect(x, y, 1, 2, "ffd462")
    elif key == "@csharp":
        for a in range(24):
            n = min(11, 2 + min(a, 23 - a) * 2)
            rect(12 - n, a, n * 2, 1, "a768cd" if a < 12 else "783cad")
        word(12, 16, "C#", "ffffff", 1.22, True)
    elif key == "@vscode":
        for i in range(17):
            rect(1 + i, 4 + round(i * 0.75), 3, 4, "1574b3")
            rect(1 + i, 16 - round(i * 0.83), 3, 4, "31a8ea")
        for j in range(6):
            rect(17 + j, 1 + j // 2, 1, 22 - j, "3ebaff")
    elif key == "@java":
        for x, y, w in [(3, 12, 14), (4, 14, 12), (6, 16, 8), (5, 19, 12), (2, 21, 18)]:
            rect(x, y, w, 1, "4391d5")
        rect(17, 12, 3, 3, "4391d5")
        for i in range(10):
            rect(round(10 + 2 * math.sin(0.65 * i)), i + 1, 2, 1, "f27131")
            if i > 4:
                rect(round(14 + math.sin(i)), i, 2, 1, "f49c43")
    elif key == "@chip":
        for i in range(4, 22, 3):
            rect(i, 0, 1, 24, "9caeba")
            rect(0, i, 24, 1, "9caeba")
        pix(3, 3, 18, 18, "4e7089", 1)
        pix(4, 4, 16, 16, "192e49", 1)
        rect(5, 5, 14, 1, "385874")
        rect(6, 17, 2, 2, "ffc972")
        if icon_key(name).startswith("stm32"):
            word(12, 15, "32", "adf3ff", 1, True)
        else:
            pix(8, 8, 8, 8, "52c6b7", 1)
            rect(9, 9, 6, 2, "8ce2d8")
    elif key == "@radar":
        for r in (10, 6, 2):
            for i in range(90):
                a = i * math.tau / 90
                rect(
                    round(11 + r * math.cos(a)),
                    round(12 + r * math.sin(a)),
                    1,
                    1,
                    "47b69a",
                )
        for i in range(10):
            rect(11 + i, 12 - i, 2, 2, "92f3be" if dark else "146f5d")
        rect(4, 8, 3, 3, "ff9160")
        rect(15, 17, 2, 2, "ffbd51")
    elif key == "@cube":
        put('<polygon points="2,6 12,1 22,6 12,11" fill="#ffbd53"/>')
        put('<polygon points="2,8 11,13 11,23 2,18" fill="#ed773e"/>')
        put('<polygon points="13,13 22,8 22,18 13,23" fill="#aa5130"/>')
    elif key == "@drone":
        for i in range(7):
            for j in (1, -1):
                for k in (1, -1):
                    rect(11 + j * i, 11 + k * i, 2, 2, fg)
        for x in (1, 16):
            for y in (1, 16):
                pix(x, y, 7, 7, "6cadd3", 2)
                pix(x + 1, y + 1, 5, 5, slot, 1)
                rect(x + 3, y + 3, 1, 1, "f36945")
        pix(8, 7, 8, 10, "e7753a", 2)
    else:
        # Unknown names always get a stable, non-letter sprite.
        seed = hashlib.sha256(icon_key(name).encode()).digest()
        tone = ["5caad6", "b283d3", "4dbdac", "ed8e51", "d86776", "88bd55"][seed[0] % 6]
        eye = ["ffdb71", "a4f4f4", "faf4de", "a3fa9f"][seed[1] % 4]
        rect(11, 3, 2, 4, "738b9b")
        pix(9, 0, 6, 5, tone, 1)
        pix(0, 11, 24, 6, tone, 1)
        pix(2, 6, 20, 15, tint(tone, "000000", 22), 3)
        pix(3, 6, 18, 13, tone, 2)
        rect(6, 6, 12, 1, tint(tone, "ffffff", 50))
        pix(5, 9, 14, 8, "142339", 2)
        for x in (8, 14):
            rect(x, 11, 2, 2 + seed[2] % 3, eye)
        for x in (6, 11, 16):
            rect(x, 20, 2, 3, "87a4b6")


def mark(s, x, y, z):
    group(x, y, z)
    label = s
    s = match_icon(s)
    if s == "C++":
        for a in range(24):
            n = min(10, 2 + min(a, 23 - a) * 2)
            rect(12 - n, a, n * 2, 1, "72baf7" if a < 12 else "3074ba")
        rect(5, 8, 3, 9, "ffffff")
        rect(7, 6, 7, 3, "ffffff")
        rect(7, 16, 7, 3, "ffffff")
        for a in [12, 18]:
            rect(a, 12, 5, 1, "ffffff")
            rect(a + 2, 10, 1, 5, "ffffff")
    elif s == "Python":
        for j, c in [(0, "4d97d0"), (1, "ffce4c")]:
            if j:
                put('<g transform="translate(24 24) rotate(180)">')
            pix(6, 1, 12, 10, c, 2)
            pix(1, 7, 12, 10, c, 2)
            rect(8, 12, 6, 5, slot)
            rect(1, 6, 11, 1, slot)
            rect(8, 3, 2, 2, "fffadc")
            rect(7, 2, 9, 1, "7ec8f5" if not j else "e9aa33")
            if j:
                end()
    elif s == "Linux":
        sprite(
            1,
            0,
            dict(
                a="070f20", b="243141", w="f5f1d5", o="ffb930", y="ffdb56", k="ffffff"
            ),
            """
........aaaaaa........
.......abbbbaaa.......
......abaaaaaaaa......
......aaawwaawwa......
......aawkwawkwa......
......aaawwoowwa......
......aaaoyyyyooa.....
......aaawwoooaa......
.....aaaawwwwwwaa.....
.....aaawwwwwwwaaa....
....aaawwwkkkwwwaaa...
....aaawwwkkkkwwaaa...
...aaawwwkkkkkkwwaaa..
...aaawwwkkkkkkwwaaa..
..aaawwwwkkkkkkwwwaaa.
..aaawwwwkkkkkkwwwaaa.
..aaawwwwkkkkkwwwwaaa.
..aaawwwwwwwwwwwwwaaa.
...aaaoowwwwwwwwwooa..
...ooyyoowwwwwwooyyoo.
..ooyyyyooaaaaooyyyyoo
.ooyyyyyyooooooyyyyyyo
..ooooooo.....ooooooo.
""",
        )
    elif s == "ROS":
        for a in [2, 10, 18]:
            for b in [2, 10, 18]:
                pix(a, b, 5, 5, "9cd2ea" if dark else "385a72", 1)
    elif s == "Qt":
        pix(1, 2, 22, 20, "61bb59", 2)
        rect(3, 2, 18, 1, "a4e985")
        word(12, 16, "Qt", "ffffff", 1.2, True)
    elif s == "PX4":
        for xx, yy in [(2, 2), (16, 2), (2, 16), (16, 16)]:
            pix(xx, yy, 6, 6, "ef7155", 1)
            rect(xx + 2, yy + 2, 2, 2, slot)
        for i in range(10):
            for j in [-1, 1]:
                rect(11 + j * i, 11 - i, 2, 2, fg)
                rect(11 + j * i, 11 + i, 2, 2, fg)
        pix(9, 7, 6, 10, "ef7951", 1)
        rect(11, 7, 2, 3, "ffda8e")
    elif s in BRANDS:
        brand_icon(s)
    else:
        themed_icon(s, label)
    end()


def item(s, x, y, z):
    group(x, y, z)
    ink = "152439" if dark else "593728"
    p = dict(
        k=ink,
        b="528bb7",
        w="fff1c9",
        o="e6994a",
        r="db5342",
        g="73bb83",
        l="c5efc8",
        y="f7cf70",
        a="86452b",
        f="8684cf",
        c="82d9dc",
        t="28557c",
    )
    art = {
        "book": """
...aaaaaaaaaaa..
..ayyyyyyyyyya..
.aowwwwwwwwwa...
.aaaaaaaaaaaaa..
.aoorrrrrrrroa..
.ayorrrrrrrroa..
.aoorrrwwrrroa..
.aoorrwwwwrroa..
.ayorrrwwrrroa..
.aoorrrrrrrroa..
.aoorrrrrrrroa..
.aoyyyyyyyyyya..
.aaaaaaaaaaaaa..
..wwwwwrrwwww...
..aaaaarrraaa...
.......r.r......
""",
        "bag": """
.....aaaaaa.....
....ay....ya....
...aaaaaaaaaa...
..aoyyyyyyyyoa..
..aooooooooooa..
.aaooaaaaaaooaa.
.aaoaaaaaaaaoaa.
.aaoyyowwoyyoaa.
.aaoyyowwoyyoaa.
.aaoyyyyyyyyoaa.
.aaooaaaaaaooaa.
.aaoyyyyyyyyoaa.
..aoooowwooooa..
..aooooyyooooa..
..aaaaaaaaaaaa..
""",
        "map": """
.....yy.........
....ywwy........
...oywwyo.......
...oywwyo.......
....oooo........
...ww..wgg..ww..
.wwlwggwggwwlw..
.wglwggwlgwwgw..
.wglwlgwllwwgw..
.wllwwwbblwwlw..
.wwlwbwblgwwlw..
.wbbwbwwggwwgw..
.wggwlwwlgwwgw..
.wwww..www..ww..
""",
        "cam": """
................
....bbbbbbb.....
.ww.bcccccb.....
.bbbbbbbbbbbbbb.
.bwwttttttttbrb.
.bttttccccccttb.
.btttccttttcctb.
.btttctbwwttctb.
.btttctbwcttctb.
.btttcttttbtctb.
.btttccttttcctb.
.bttttccccccttb.
.bttttttttttttb.
.bbbbbbbbbbbbbb.
""",
        "screen": """
................
.ffffffffffffff.
.fwwwwwwwwwwwwf.
.fttttttttttttf.
.ftggtttttttttf.
.fttggttttttttf.
.ftttggtttttttf.
.fttggttttttttf.
.ftggtttggggttf.
.fttttttttttttf.
.ffffffffffffwf.
.ffffffffffffff.
......bbbb......
......bbbb......
....ffffffff....
................
""",
    }[s]
    if s == "map" and not dark:
        p.update(w="c8974a", o="bf511b", y="ff9627", g="548a54")
    sprite(0, 0, p, art)
    end()


def make(config, theme, mobile=False, en=False):
    global out, glyphs, dark, slot, fg
    out = []
    glyphs = {}
    dark = theme == "night"
    w = 400 if mobile else 800
    bg, fg, sub, slot, edge, muted, gold = (
        ("0d1117", "f3f0db", "c6d4e0", "162436", "364a5f", "6c8ca1", "ffda86")
        if dark
        else ("ffffff", "2e353a", "42515b", "f8f3e6", "d9c7a7", "996833", "8e5527")
    )
    panel, border, thin, accent, face = (
        ("15243e", "7295be", "385375", "ffdb86", "f2f3e2")
        if dark
        else ("fff2d1", "936337", "d4a659", "8d4928", "533e32")
    )
    name = config["name"]
    size = 1.32 if mobile else 1.5
    intro = [
        line
        for txt in config["intro"]
        for line in wrap(
            txt, size, (232 if mobile else 380) if en else (269 if mobile else 413)
        )
    ]
    h = (
        (164 + 24 * max(0, len(intro) - 3))
        if mobile
        else (156 + 30 * max(0, len(intro) - 2))
    )
    # border
    pix(0, 0, w, h, edge, 6)
    pix(2, 2, w - 4, h - 5, border, 5)
    pix(4, 4, w - 8, h - 9, panel, 4)
    for x, y in [(9, 9), (w - 10, 9), (9, h - 11), (w - 10, h - 11)]:
        rect(x - 3, y - 3, 7, 7, thin)
        star(x, y, accent)
    for x in [8, w - 9]:
        rect(x, 19, 1, h - 39, thin)
    for y in [8, h - 11]:
        rect(19, y, w - 38, 1, thin)
    # forest vignette along the right edge
    if not mobile:
        R = random.Random(7)
        for i in range(57):
            x = R.randint(570, 775)
            y = R.randint(18, h - 26)
            if i % 10:
                rect(x, y, 2, 2, R.choice([thin, border]))
            else:
                put(f'<g style="animation:shine 3s steps(3) {-i * 0.16}s infinite">')
                star(x, y, accent, 1.4)
                end()
        for n, color in enumerate(
            (["203756", "192e49", "0e1c33"] if dark else ["f1dba5", "eac48b", "d8a873"])
        ):
            for x in range(580 + 24 * n, 780, 13):
                f = int((x - 572) * 0.27) + R.randint(-15, 14) - 14 * n
                for j in range(max(f, 0)):
                    y = h - 12 - f + j
                    k = int((j % 10) * 0.47 + j * 0.125)
                    rect(x - k, y, min(2 * k + 1, w - 14 - x + k), 1, color)
        # moon
        if not dark:
            for a in range(8):
                rr = math.pi * a / 4
                rect(
                    round(713 + 18 * math.cos(rr)),
                    round(48 + 18 * math.sin(rr)),
                    3,
                    3,
                    "ed9238",
                )
        for j in range(25):
            r = round(math.sqrt(156 - (j - 12) ** 2))
            rect(
                714 - r,
                37 + j,
                2 * r,
                1,
                accent if dark else ("ffca59" if j < 16 else "f69933"),
            )
        if dark:
            for j in range(23):
                r = round(math.sqrt(132 - (j - 11) ** 2))
                rect(720 - r, 34 + j, 2 * r, 1, panel)
        if not dark:
            for a, b in [(657, 55), (725, 68)]:
                pix(a, b, 35, 5, "ffffff", 2)
                pix(a + 10, b - 6, 12, 9, "ffffff", 2)
                pix(a + 5, b - 3, 6, 5, "ffffff", 1)
        cat(25, 20, 3.2)
        star(39, 43, accent, 2)
        star(149, 91, border, 1.6)
        star(131, 32, accent, 1.6)
        rect(174, 29, 2, 94, thin)
        name_width = word(
            203, 56, name, accent, fit(name, 3.55, 336, 1.45, "name", 1), spacing=1
        )
        for j, txt in enumerate(intro):
            word(205, 92 + 30 * j, txt, face, size)
        hx = round(227 + name_width)
        hy = 39
    else:
        cat(20, 36, 1.98)
        star(33, 32, accent, 1.6)
        star(79, 102, border)
        name_width = word(
            114, 48, name, accent, fit(name, 2.8, 181, 1.19, "name", 1), spacing=1
        )
        for j, txt in enumerate(intro):
            word(114, 78 + j * 24, txt, face, size)
        hx = round(137 + name_width)
        hy = 31
    for i in range(3):
        sprite(
            hx + 23 * i,
            hy,
            {"r": "f45c55", "w": "ffbd8b", "s": "b63241"},
            """
.rr...rr.
rwrr.rrrr
rrrrrrrrr
rrrrrrrrs
.rrrrrrs.
..rrrrs..
...rrs...
....s....
""",
            2,
        )
    put('<g style="animation:bob 1.5s steps(2) infinite">')
    for i in range(4):
        rect(w - 46 + i * 2, h - 30 + i * 2, 14 - i * 4, 2, accent)
    end()

    def head(y, kind, title):
        item(kind, 7, y, 2)
        width = word(48, y + 25, title, gold, 2, spacing=1)
        start = 64 + width if en else 172
        rect(start, y + 17, w - start - 23, 2, edge)
        star(w - 15, y + 17, muted, 2)

    y = h + 72
    if config["projects"]:
        head(h + 21, "book", "Adventure Log" if en else "探索日志")
        for ic, label, txt in config["projects"]:
            item(ic, 10, y, 1.8)
            if mobile:
                word(51, y + 15, label, fg, fit(label, 1.41, 334, 1.1, "title"))
                lines = wrap(txt, 1.25, 332 if en else 275)
                for j, line in enumerate(lines):
                    word(51, y + 38 + 20 * j, line, sub, 1.25)
                y += 38 + 20 * len(lines)
            else:
                font_size, divider, left = (1.59, 194, 210) if en else (1.67, 163, 185)
                titles = wrap(label, font_size, divider - 60 if en else 104)
                lines = wrap(txt, 1.48, 582 if en else 602)
                count = max(len(titles), len(lines))
                for j, line in enumerate(titles):
                    word(52, y + 21 + 25 * j, line, fg, font_size)
                rect(divider, y + 8, 2, 16 + (count - 1) * 25, edge)
                for j, line in enumerate(lines):
                    word(left, y + 21 + 25 * j, line, sub, 1.48)
                y += 47 + 25 * (count - 1)
        yy = y + 10
    else:
        yy = h + 21
    height = yy
    if config["skills"]:
        head(yy, "bag", "Tech Backpack" if en else "技术背包")
        y = yy + 60
        num = 3 if mobile else 6
        for i, n in enumerate(config["skills"]):
            x = 5 + i % num * (132 if mobile else 134)
            t = y + (i // num) * 110
            for m, k, c in [(0, 109, edge), (2, 105, slot)]:
                pix(x + m, t + m, 119 - 2 * m, k - 8, c, 5 - m)
            rect(x + 6, t + 3, 107, 2, "263b52" if dark else "fffdf5")
            rect(x + 7, t + 95, 105, 3, "0e192c" if dark else "ecdcbc")
            if units(n) <= 106:
                mark(n, x + 35, t + 11, 2)
                word(x + 59, t + 84, n, fg, fit(n, 1.68, 106, 1.0, "skills"), True)
            else:
                lines = wrap(n, 1.15, 106)
                if len(lines) > 2:
                    raise ValueError(f"skills 中的 {n} 太长，请用更短的名称。")
                mark(n, x + 35, t + 8, 2)
                for j, part in enumerate(lines):
                    word(x + 59, t + 71 + j * 17, part, fg, 1.15, True)
        height = t + 104
    anim = "<style>@keyframes blink{0%,63%,67%,100%{transform:scaleY(1)}65%{transform:scaleY(.13)}}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(4px)}}@keyframes shine{0%,100%{opacity:1}50%{opacity:.22}}@media(prefers-reduced-motion:reduce){g{animation:none!important}}</style>"
    data = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{height}" viewBox="0 0 {w} {height}" shape-rendering="crispEdges">{anim}<defs>'
        + "".join(glyphs.values())
        + "</defs>"
        + "".join(out)
        + "</svg>"
    )
    ET.fromstring(data)
    return data


def publish(en):
    config = load_config(en)
    prefix = "en-" if en else ""
    images = {}
    for theme in ("night", "day"):
        for mobile in (False, True):
            images[prefix + theme + ("-sm" if mobile else "") + ".svg"] = make(
                config, theme, mobile, en
            )
    # Include the rendered version in image URLs so a previous cached image is not reused.
    version = hashlib.sha256("".join(images.values()).encode()).hexdigest()[:12]
    alt = " ".join(
        [
            config["name"],
            *config["intro"],
            *(
                (f"{title} · {desc}" if en else f"{title}，{desc}")
                for _, title, desc in config["projects"]
            ),
            (", " if en else "、").join(config["skills"]),
        ]
    ).strip()
    readme = ROOT / ("README.en.md" if en else "README.md")
    md = readme.read_text(encoding="utf8")
    md, n = re.subn(
        rf'assets/profile/({prefix}(?:night|day)(?:-sm)?\.svg)(?:\?v=[a-f0-9]+)?(?=")',
        lambda m: f"assets/profile/{m[1]}?v={version}",
        md,
    )
    if n != 5:
        raise ValueError("README.md 中的 picture 图片路径已变动，请检查。")
    md, n = re.subn(
        rf'(<img [^>]*src="assets/profile/{prefix}day\.svg[^"]*" alt=")[^"]*(")',
        lambda m: m[1] + html.escape(alt) + m[2],
        md,
    )
    if n != 1:
        raise ValueError("README.md 缺少简介图片的 alt 属性。")
    for name, data in images.items():
        (ROOT / "assets/profile" / name).write_text(data, encoding="utf8")
    readme.write_text(md, encoding="utf8")
    print(
        f"{readme.name} 成功生成四个版本，包含 {len(config['projects'])} 个项目和 {len(config['skills'])} 项技术。"
    )


if __name__ == "__main__":
    try:
        for en in (False, True):
            publish(en)
    except (ValueError, yaml.YAMLError) as exc:
        print(f"profile.yml 配置错误\n{exc}", file=sys.stderr)
        sys.exit(1)
