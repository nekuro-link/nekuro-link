from math import sqrt, tau, cos, sin

import random


def start():
    global a
    a = []


def put(s):
    a.append(s)


def fill(x, y, w, h, c):
    put(f'<path fill="#{c}" d="M{x} {y}h{w}v{h}h-{w}z"/>')


def pix(x, y, w, h, c, k=1):
    fill(x + k, y, w - 2 * k, h, c)
    fill(x, y + k, w, h - 2 * k, c)


def cross(x, y, c, r=2):
    fill(x - r, y, r * 2 + 1, 1, c)
    fill(x, y - r, 1, r * 2 + 1, c)


def circle(cx, cy, r, c):
    for j in range(-r, r + 1):
        w = int(sqrt((r + 0.28) ** 2 - j * j))
        fill(cx - w, cy + j, 2 * w + 1, 1, c)


def grid(s, pal, x, y):
    for j, row in enumerate(s.strip().splitlines()):
        for i, ch in enumerate(row):
            if ch in pal:
                fill(x + i, y + j, 1, 1, pal[ch])


ART = {}


def save(name, w, h, anim=""):
    ART[name] = (w, h, "".join(a), anim)


def symbol(n, x, y):
    if n == 0:
        grid(
            """
.........ggggg.
.......gglllgg.
......gllhlggg.
.gggg.glhlggg..
.glhgg.hlggg...
..gglhghg......
...ggglh.......
.....ghg.......
......lg.......
.....ggg.......
...dddooodd....
..doobbbbood...
..dddddddddd...
""",
            dict(
                g="39834f", l="95d44c", h="efff92", o="d48541", d="8d492c", b="ffdb7e"
            ),
            x - 7,
            y - 6,
        )
    elif n == 1:
        circle(x - 1, y, 6, "eba035")
        circle(x - 1, y - 1, 5, "ffea79")
        circle(x + 2, y - 2, 5, "253968")
        cross(x + 3, y - 2, "fffadc", 2)
        cross(x + 6, y + 1, "ffb454", 1)
        fill(x - 5, y - 2, 1, 4, "fffdcf")
    elif n == 2:
        grid(
            """
.i...........i.
.ib.........bi.
.ibbiiiiiiibbi.
.ibbbbbbbbbbbi.
.ibbbaabbbbbbi.
ibbbbbbbbbbbbbi
ibbwwbbbbwwbbbi
ibbyybbbbyybbbi
ibbrrbbpbbrrbbi
.ibbbbbbbbbbbi.
..iiiiiiiiiii..
..rooooooorr...
..rrrrrrrrrrr..
..........rr...
""",
            dict(
                i="081124",
                b="162039",
                a="394e73",
                w="fffdc5",
                y="ffcc4b",
                r="f34239",
                p="ff9890",
                o="ff8551",
            ),
            x - 7,
            y - 7,
        )
    elif n == 3:
        grid(
            """
.......h.......
......hho......
......hho......
.....hhhho.....
hhhhhhhhhoooooo
.ohhhhhhoooooo.
..ohhhhoooooo..
...ohhoooooo...
...hoooooooo...
...oooosoooo...
..oooss..sooo..
..oo......soo..
..o.........o..
""",
            dict(h="fff197", o="ffbb36", s="e9842c"),
            x - 7,
            y - 6,
        )
    elif n == 4:
        grid(
            """
.......o.....
......oo.....
......ooo....
.....ohoo....
..o.ohhhoo...
..ooohhhho.o.
.oooohhhhooo.
.ooohhhhoooo.
ooohoowwoooos
ooohhwwwhooos
.oshwwwwwhos.
.sshwwwwwhss.
..sshwwwhss..
....sssss....
""",
            dict(s="b93937", o="ff692d", h="ffbf42", w="fff1ac"),
            x - 6,
            y - 7,
        )
    elif n == 5:
        for k in range(3):
            for j in range(5):
                rad = j + int(k * 0.62)
                fill(
                    x - rad,
                    y - 7 + k * 3 + j,
                    2 * rad + 1,
                    1,
                    ["99eb91", "4dc977", "24936b"][k],
                )
                fill(
                    x, y - 7 + k * 3 + j, rad + 1, 1, ["45be72", "178367", "0e665a"][k]
                )
        fill(x - 1, y + 4, 3, 3, "db9847")
        cross(x, y - 6, "fff091", 1)


def badge(i):
    start()
    for x in (9, 19):
        for j in range(11):
            b = (j // 4) * (-1 if x == 9 else 1)
            q = max(0, j - 7)
            fill(x + b + q, 22 + j, 7 - 2 * q, 1, "76253a")
            if q < 3:
                fill(x + b + q + 1, 22 + j, 5 - 2 * q, 1, "e14138")
            if q < 2:
                fill(x + b + q + 1, 22 + j, 1, 1, "ff7640")
    for r, c in [
        (13, "804329"),
        (12, "ffbe42"),
        (11, "ffe282"),
        (10, "ac6028"),
        (9, ["224948", "253968", "f6bf71", "384174", "482843", "153e4c"][i]),
    ]:
        circle(17, 14, r, c)
    for x, y in ((5, 14), (17, 2), (29, 14), (17, 26)):
        cross(x, y, "fff7b9", 1)
    for x, y in ((10, 5), (8, 7), (7, 9), (23, 23), (26, 20)):
        fill(x, y, 2, 1, "fffdbc")
    symbol(i, 17, 14)
    cross(3, 6, "f6bb4a", 1)
    cross(30, 23, "e6a93c", 1)
    save("badge" + str(i), 35, 34)


for i in range(6):
    badge(i)
start()
grid(
    """
...yyyyyyyyyy...
...yhhhhhoooo...
.yyoyyhhyooyoyy.
.y.oyyhhyooyo.y.
.y.oyyhhyooyo.y.
.yyooyyyyooyoyy.
...ooyyyyooo....
....ooyyyoo.....
.....ooooo......
.......yo.......
......oyoo......
.....oyhhyo.....
....dddddddd....
....dbbyybbd....
...dddddddddd...
""",
    dict(y="ffbd38", h="ffef94", o="be692c", b="bf6d37", d="854329"),
    0,
    1,
)
save("cup", 16, 16)
start()
for x, y, r in [(4, 5, 3), (11, 4, 3), (7, 2, 4)]:
    fill(x - 1, y + 4, 3, 8, "834627")
    for k in range(3):
        for j in range(3):
            q = min(r, j + k)
            fill(
                x - q,
                y + k * 3 + j - 2,
                1 + 2 * q,
                1,
                ["a1cf4c", "59a94f", "258259"][k],
            )
            fill(x, y + k * 3 + j - 2, 1 + q, 1, ["6fb849", "338953", "195b4b"][k])
cross(8, 1, "ffd14c", 1)
save("tree", 16, 16)


def chest(x, y, opened):
    # lid
    ink = "461f25"
    shine = "fff19a"
    gold = "f0ac33"
    copper = "ac5223"
    if opened:
        pix(x, y - 11, 34, 14, ink, 2)
        pix(x + 1, y - 10, 32, 12, gold, 2)
        pix(x + 3, y - 9, 28, 10, copper, 1)
        pix(x + 4, y - 8, 26, 9, "642832")
        fill(x + 5, y - 5, 24, 4, "aa3c28")
        fill(x + 4, y - 3, 26, 4, "ff8828")
    else:
        pix(x, y - 9, 34, 14, ink, 2)
        pix(x + 1, y - 8, 32, 11, copper, 2)
        pix(x + 1, y - 7, 32, 7, "d9742a", 2)
        fill(x + 3, y - 7, 28, 2, "ffa63e")
        fill(x + 2, y - 3, 30, 2, "983420")
        for k in [3, 26]:
            fill(x + k, y - 8, 5, 10, gold)
            fill(x + k + 1, y - 8, 2, 7, shine)
    pix(x - 1, y, 36, 17, ink, 2)
    fill(x + 1, y + 1, 32, 14, "8b362a")
    for k in [3, 8, 13]:
        fill(x + 2, y + k, 30, 2, "be4824")
        fill(x + 2, y + k, 30, 1, "e77529")
    for k in [2, 27]:
        fill(x + k, y + 2, 5, 13, copper)
        fill(x + k, y + 2, 4, 13, gold)
        fill(x + k, y + 3, 1, 10, shine)
        for o in [5, 12]:
            fill(x + k + 1, y + o, 2, 1, copper)
    fill(x, y + 1, 34, 2, gold)
    fill(x + 1, y + 1, 31, 1, shine)
    fill(x + 2, y + 14, 30, 1, gold)
    pix(x + 12, y + 2, 10, 9, ink)
    pix(x + 13, y + 2, 8, 8, gold)
    fill(x + 14, y + 2, 6, 1, shine)
    fill(x + 15, y + 4, 4, 3, ink)
    fill(x + 16, y + 7, 2, 2, ink)
    if opened:
        for k in (3, 8, 12, 20, 25, 29):
            pix(x + k - 1, y - 2 - (k % 3), 5, 4, gold)
            fill(x + k, y - 2 - (k % 3), 3, 2, shine)
        fill(x, y, 34, 1, "fffcb9")


start()
chest(2, 14, False)
cross(34, 4, "ffbf3f", 2)
cross(5, 3, "ffbf3f", 1)
save("box", 38, 34)


def gem(i, x, y):
    if i == 0:
        for k in range(5):
            u, v = round(6 * sin(k * tau / 5)), round(-6 * cos(k * tau / 5))
            circle(x + u, y + v, 4, "de5481")
            circle(x + u, y + v - 1, 3, "ffb4d0")
            fill(x + u - 1, y + v - 3, 2, 1, "fff9ee")
        circle(x, y, 3, "ffe876")
        cross(x, y, "ffffff", 1)
    if i == 1:
        for r, c in [(8, "1e6961"), (7, "58c6a8"), (6, "154755")]:
            circle(x, y, r, c)
        pix(x - 4, y - 10, 9, 4, "c77337")
        fill(x - 3, y - 10, 7, 2, "ffe28c")
        for dx, dy in [(-3, 2), (2, -2), (3, 3), (-2, -3)]:
            cross(x + dx, y + dy, "f6fa82", 1)
        fill(x - 6, y - 2, 1, 3, "f0ffff")
    if i == 2:
        grid(
            """
........h........
.......hho.......
.......hho.......
....h..hhho.o....
....hh.hhhooo....
.....hhhoooo.....
.h..ohhhoooos..o.
.hhhhhhhoooooooo.
..hhhhhhoooooso..
..ohhhhhoooooso..
...ohhhhooooos...
....ohhhossss....
...ooosshssoo....
..oss...h..sss...
........h........
........h........
.........h.......
""",
            dict(h="ffcb4d", o="ff7428", s="ec3922"),
            x - 8,
            y - 8,
        )
    if i == 3:
        for j in range(6):
            t = j * tau / 6
            for length in range(10):
                cx = x + round(length * sin(t))
                cy = y + round(length * cos(t))
                fill(cx - 1, cy - 1, 3, 3, "57afea")
                if length == 5:
                    for k in [-1, 1]:
                        for n in range(4):
                            fill(
                                cx + round(n * sin(t + k * 0.88)),
                                cy + round(n * cos(t + k * 0.88)),
                                2,
                                2,
                                "99f2ff",
                            )
        for j in range(6):
            t = j * tau / 6
            for length in range(10):
                fill(x + round(length * sin(t)), y + round(length * cos(t)), 1, 1, "e7ffff")
        circle(x, y, 3, "a2efff")
        cross(x, y, "ffffff", 2)


for i in range(4):
    start()
    cx = 45
    cy = 27
    col = ["ff82ae", "86f7b3", "ffc653", "90e6ff"][i]
    put(
        f'<defs><radialGradient id="g"><stop stop-color="#{col}" stop-opacity=".7"/><stop offset="1" stop-color="#{col}" stop-opacity="0"/></radialGradient></defs>'
    )
    put('<circle fill="url(#g)" cx="45" cy="31" r="34"/>')
    for j in range(24):
        ang = j * tau / 24
        x = round(45 + 37 * cos(ang))
        y = round(42 + 36 * sin(ang))
        put(f'<path fill="#{col}" opacity=".13" d="M43 54L{x} {y}L47 54z"/>')
    fill(17, 74, 58, 3, "101b2d")
    fill(23, 77, 43, 2, "14203a")
    chest(28, 57, True)
    put('<g style="animation:fly 2.8s steps(12) infinite,emerge .55s steps(8) 1">')
    gem(i, cx, cy)
    put("</g>")
    R = random.Random(80)
    for j in range(28):
        x = R.randrange(12, 80)
        y = R.randrange(9, 66)
        if 32 < x < 59 and 13 < y < 63:
            continue
        put(
            f'<g style="animation:glint 1.9s steps(6) -{R.random() * 2:.2f}s infinite">'
        )
        cross(x, y, ("fff0ad" if j % 3 else col), R.choice([1, 2]) if j % 2 == 0 else 0)
        put("</g>")
    save(
        "loot" + str(i),
        90,
        84,
        "@keyframes fly{0%,100%{transform:translateY(1px)}50%{transform:translateY(-3px)}}@keyframes emerge{0%{opacity:0;transform:translateY(24px)}100%{opacity:1;transform:translateY(0)}}@keyframes glint{0%,100%{opacity:0;transform:translateY(5px)}45%{opacity:1}80%{opacity:.5;transform:translateY(-5px)}}",
    )
