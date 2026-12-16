from PIL import Image, ImageDraw, ImageFont
import math as m
import random
from pathlib import Path

W = 480


def col(c):
    return tuple(bytes.fromhex(c))


def mix(c, z, a):
    return tuple(round(i + (j - i) * a) for i, j in zip(c, z))


def draw(nums, year, file, mobile=False):
    H = 132 if mobile else 113
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    R = random.Random(77)
    pick = R.choice

    def line(x, y, x2, y2, c):
        d.line((x, y, x2, y2), c)

    def pix(x, y, c):
        d.point((x, y), c)

    def disk(x, y, r, c):
        d.ellipse((x - r, y - r, x + r, y + r), c)

    for y in range(83):
        stop = [
            (0, "101a3b"),
            (25, "2e4169"),
            (49, "816391"),
            (64, "eb9a92"),
            (77, "ffda94"),
            (84, "e38c6f"),
        ]
        for (a, c), (b, k) in zip(stop, stop[1:]):
            if a <= y < b:
                line(0, y, W, y, mix(col(c), col(k), ((y - a) // 2) * 2 / (b - a)))
    for i in range(100):
        pix(R.randrange(W), R.randrange(42), pick(["#7f91c7", "#9d93c9", "#fff3d7"]))
    for i in range(25):
        x = R.randrange(W)
        y = R.randrange(32, 62)
        for j in range(3):
            line(
                x - j * 6,
                y + j * 2,
                x + R.randrange(10, 60),
                y + j * 2,
                mix(bg.getpixel((x, y)), (255, 180, 186), 0.28),
            )
    for r, c in [(15, "354770"), (12, "465c85"), (10, "647da1"), (8, "fff6e1")]:
        disk(398, 19, r, "#" + c)
    disk(401, 16, 7, "#465c85")
    for z, colors in enumerate(
        [["8e6990", "655580"], ["514875", "393863"], ["232f52", "1b2646"]]
    ):
        v = 0
        for x in range(W):
            v = 0.9 * v + R.uniform(-1, 1)
            y = int(
                56
                + z * 10
                + 7 * m.sin(x * 0.034 + z * 2)
                + 3 * m.sin(x * 0.08)
                + 2 * m.cos(x * 0.12)
                + v
            )
            line(x, y, x, 86, "#" + colors[0])
            line(x, y + 2 + int(4 * m.sin(0.2 * x)), x, 86, "#" + colors[1])
            if z > 0 and R.random() < 0.35:
                h = R.randrange(3, 12 + z * 2)
                for j in range(h):
                    a = int(0.12 * j + 0.34 * (j % 4))
                    line(x - a, y - h + j, x + a, y - h + j, "#" + colors[1])
    d.rectangle((0, 81, W, H), "#101a30")
    for i in range(900):
        x = R.randrange(W)
        y = R.randrange(79, 94)
        line(
            x,
            y,
            x + R.randrange(1, 6),
            y,
            pick(["#263251", "#354067", "#1d2946"]) if y < 87 else "#182239",
        )
    for i in range(50):
        x = R.randrange(W)
        y = R.randrange(82, 92)
        pix(x, y, pick(["#efb671", "#bf7475", "#9292cc"]))
    font = ImageFont.truetype(
        str(
            Path(__file__).resolve().parents[1]
            / "profile/font/fusion-pixel-12px-proportional-zh_hans.ttf"
        ),
        16 if mobile else 12,
    )
    pal = [
        "233b58 3f6986 6598ba b2dbe9 eefbf7",
        "582e50 92496b c76584 f2989f ffc8b0",
        "124046 19605d 368774 77b366 c6db76",
        "61304a a94245 de6a3c f69641 ffcb62",
    ]
    lamps = []
    for i, n in enumerate(nums):
        x = 22 + i * 36
        p = pal[((i + 1) % 12) // 3].split()
        h = min(61, 21 + round(5 * m.log2(1 + n)))
        y = 83 - h
        d.rectangle((x - 2, y + 4, x + 1, 83), "#161929")
        line(x - 1, y + 4, x - 1, 81, "#855347")
        for j in (-1, 1):
            line(x, 78, x + j * 5, 71, "#30223b")
            line(x, 82, x + j * 5, 84, "#342642")
        levels = 4 if n else 3
        for j in reversed(range(levels)):
            yy = y + int((h - 14) * j / (levels - 1))
            width = 5 + j * 2 + (1 if n else 0)
            for a in range(11):
                rad = round((a + 1) ** 0.75 * width / 6)
                for b in range(-rad, rad + 1):
                    v = a + 2 * (b / width) + R.uniform(-2, 2)
                    k = (
                        0
                        if v > 8
                        else 1
                        if v > 6
                        else 2
                        if v > 4
                        else 3
                        if v > 2
                        else 4
                    )
                    pix(x + b, yy + a + R.randrange(2) - (abs(b) // 4), "#" + p[k])
            for j2 in range(width * 2):
                dx = R.randint(-width, width)
                dy = R.randint(0, 2)
                line(x + dx, yy + 8, x + dx, yy + 10 + dy, "#" + p[pick([0, 1])])
        if n:
            for j in range(min(n, 12)):
                lamps.append(
                    (
                        x + round((4 + j * 0.35) * m.cos(j * 2.42)),
                        y + 7 + int(j * (h - 12) / min(n, 12)),
                        R.random(),
                    )
                )
            lamps.append((x, y - 2, -1))
        d.text(
            (x, 108 if mobile else 101),
            f"{i + 1:02}",
            font=font,
            fill="#ffdf89" if n else "#98adc3",
            anchor="mm",
        )
    # Cat on a rocky outcrop
    for a in range(14):
        x = R.randint(433, 473)
        y = R.randint(80, 88)
        d.ellipse((x - 8, y - 3, x + 9, y + 6), pick(["#202a44", "#303957", "#273153"]))
    line(439, 76, 467, 76, "#6c6e8c")
    d.polygon(
        [
            (442, 60),
            (442, 51),
            (447, 56),
            (452, 56),
            (456, 51),
            (456, 64),
            (460, 75),
            (443, 75),
            (445, 65),
            (440, 62),
        ],
        "#0c1020",
    )
    line(443, 54, 443, 58, "#ffc284")
    line(442, 58, 442, 62, "#ffb766")
    line(444, 59, 444, 61, "#ffdb71")
    line(449, 57, 454, 57, "#34406a")
    line(454, 67, 457, 72, "#2d3450")
    d.rectangle((443, 64, 456, 66), "#b02e3a")
    line(443, 64, 456, 64, "#ff7848")
    d.text(
        (450, 108 if mobile else 101), str(year), font=font, fill="#ffcd86", anchor="mm"
    )
    frames = []
    for f in range(100):
        a = m.tau * f / 100
        im = bg.copy()
        d = ImageDraw.Draw(im)
        for j in range(17):
            offset = round((1 + j / 8) * m.sin(a * 3 - j * 0.42))
            line(456 + j, 64 + offset, 456 + j, 66 + offset, "#e74436")
            pix(456 + j, 64 + offset, "#ff8f52")
            if j < 14:
                line(
                    454 + j,
                    74,
                    454 + j,
                    76 + round(2 * m.sin(a * 2 - 0.5 * j)),
                    "#0c1020",
                )
        for x, y, t in lamps:
            if t == -1:
                for j in [3, 2, 1]:
                    disk(x, y, j, ["#fffde0", "#ffd153", "#bf814b"][j - 1])
                line(x - 4, y, x + 4, y, "#fff48d")
                line(x, y - 4, x, y + 4, "#fff48d")
                disk(x, y, 1, "#ffffe6")
            elif m.cos(a * 2 + t * m.tau) > -0.7:
                disk(x, y, 1, "#ffa542")
                pix(x, y, "#fffec1")
        for j in range(16):
            x = (31 + j * 37) % W
            y = 4 + (j * 89) % 35
            if m.sin(a * 2 + j) > 0.73:
                line(x - 1, y, x + 1, y, "#a9bffc")
                line(x, y - 1, x, y + 1, "#a9bffc")
                pix(x, y, "#fffbd9")
        x = round(210 - 180 * m.cos(a))
        y = round(22 + 5 * m.sin(3 * a) + 2 * m.sin(6 * a))
        for j in [-1, 1]:
            line(x + j * 2, y, x + j * 8, y - 2, "#d8e3f2")
            line(x + j * 8, y - 2, x + j * 8, y - 5, "#d4e4ff")
            k = 4 if f % 2 else 2
            line(x + j * 8 - k, y - 5, x + j * 8 + k, y - 5, "#95afdd")
            pix(x + j * 8, y - 1, "#ff765c" if j < 0 else "#73ffca")
        d.rectangle((x - 4, y - 1, x + 4, y + 2), "#121a32")
        line(x - 4, y - 1, x + 4, y - 1, "#f9e9ce")
        d.rectangle((x - 1, y + 1, x + 1, y + 3), "#517099")
        pix(x, y + 2, "#c9fafb")
        frames.append(im.resize((960, H * 2), 0))
    # Encode only changed pixels so the stationary forest isn't written 100 times.
    pal = frames[0].quantize(248)
    palette = pal.getpalette()[:744] + [0] * 24
    prev = None
    for index, frame in enumerate(frames):
        frame = frame.quantize(palette=pal, dither=0)
        frame.putpalette(palette)
        if prev is not None:
            from PIL import ImageChops

            unchanged = ImageChops.difference(
                Image.frombytes("L", frame.size, frame.tobytes()),
                Image.frombytes("L", prev.size, prev.tobytes()),
            ).point(lambda n: 255 if n == 0 else 0)
            current = frame.copy()
            frame.paste(255, mask=unchanged)
            prev = current
        else:
            prev = frame.copy()
        frames[index] = frame
    frames[0].save(
        file,
        save_all=True,
        append_images=frames[1:],
        loop=0,
        duration=80,
        optimize=False,
        disposal=1,
        transparency=255,
    )
