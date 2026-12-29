"""Original pixel landscape for the header and skyline. No external artwork."""

import struct
import zlib
from itertools import pairwise
from math import cos, exp, hypot, sin, sqrt
from random import Random


def mix(a, b, t):
    t = max(0, min(1, t))
    return tuple(round(i + (j - i) * t) for i, j in zip(a, b))


def color(value):
    return tuple(bytes.fromhex(value)) if isinstance(value, str) else value


class Pixels:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rows = [[None] * w for _ in range(h)]

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.rows[y][x] = color(c)

    def line(self, x, y, x2, y2, c):
        n = max(abs(x2 - x), abs(y2 - y), 1)
        for i in range(n + 1):
            self.put(round(x + (x2 - x) * i / n), round(y + (y2 - y) * i / n), c)

    def box(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.put(i, j, c)

    def glow(self, x, y, r, c, strength=1):
        for j in range(max(0, y - r), min(y + r + 1, self.h)):
            for i in range(max(0, x - r), min(x + r + 1, self.w)):
                t = max(0, 1 - hypot(i - x, j - y) / r) ** 2
                self.rows[j][i] = mix(self.rows[j][i], color(c), strength * t)

    def png(self):
        def chunk(name, value):
            return (
                struct.pack(">I", len(value))
                + name
                + value
                + struct.pack(">I", zlib.crc32(name + value))
            )

        rows = b"".join(
            b"\0" + bytes(v for rgb in row for v in rgb) for row in self.rows
        )
        return (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">2I5B", self.w, self.h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 9))
            + chunk(b"IEND", b"")
        )


def ridge(rng, controls, roughness):
    """Midpoint displacement with art-directed mountain summits."""
    heights = []

    def split(x, y, u, v):
        if u - x == 1:
            heights.append(round(y))
            return
        m = (x + u) // 2
        h = (y + v) / 2 + rng.uniform(-1, 1) * (u - x) ** 0.68 * roughness
        split(x, y, m, h)
        split(m, h, u, v)

    for a, b in pairwise(controls):
        split(*a, *b)
    return heights


def pine(im, rng, x, y, h, c):
    im.line(x, y, x, y - h, c)
    for i in range(2, h):
        radius = int(i * 0.21 * (1 - 0.45 * ((i // 2) % 3) / 2))
        for side in [-1, 1]:
            n = int(radius * rng.uniform(0.6, 1.22))
            im.line(x, y - h + i, x + n * side, y - h + i + n // 2, c)


def station(im):
    """Ribbed dome, slit, telescope, service wing and antenna mast."""
    dark, steel, edge = "051328", "1d3a56", "6595ae"
    im.box(526, 211, 157, 31, dark)
    im.box(510, 222, 170, 26, dark)
    im.box(521, 208, 56, 4, steel)
    im.line(522, 208, 577, 208, edge)
    im.box(514, 218, 62, 3, steel)
    im.box(510, 221, 59, 2, edge)
    for j in range(3):
        for x in range(520, 566, 6):
            im.box(x, 226 + j * 6, 4, 3, "fdb071" if (x + j) % 5 else "6a6f77")
    # Cylindrical base and bands of warm windows.
    for x in range(568, 670):
        t = (x - 568) / 102
        c = mix((54, 84, 107), (6, 16, 36), sqrt(t))
        im.box(x, 171, 1, 73, c)
        if x % 13 == 0:
            im.box(x, 174, 1, 59, steel)
    for y in [176, 196, 219, 237]:
        im.box(564, y, 110, 4, dark)
        im.box(564, y, 110, 1, edge if y == 176 else steel)
    for x in range(574, 666, 9):
        im.box(x, 184, 5, 7, "07162b")
        im.box(x, 185, 4, 5, "ffb368" if x % 4 else "99585a")
        im.box(x, 187, 5, 1, "754951")
        im.glow(x + 2, 187, 10, "ffb875", 0.32)
    for x in (579, 593, 635, 650):
        im.box(x, 205, 7, 10, dark)
        im.box(x + 1, 206, 5, 8, "ffc57a" if x != 635 else "244962")
        im.line(x + 3, 206, x + 3, 215, steel)
    # Moonlight catches the left face of each metal rib.
    for y in range(119, 175):
        width = round(sqrt(55**2 - (174 - y) ** 2))
        for x in range(-width, width + 1):
            u = x / max(width, 1)
            light = (
                0.10 + 0.66 * (1 - u) / 2 + 0.14 * cos(14 * u) + 0.15 * (174 - y) / 55
            )
            c = mix((6, 19, 42), (90, 151, 184), light**2)
            if -0.52 < u < -0.15:
                c = (4, 15, 30)
            if x == -width:
                c = (160, 224, 232)
            im.put(619 + x, y, c)
        for u in [-0.93, -0.74, -0.53, -0.15, 0.27, 0.65, 0.89]:
            xx = 619 + round(width * u)
            im.put(xx, y, steel if u < 0 else dark)
            im.put(xx + 1, y, "84bccc" if u < 0 else "3b5c72")
    for y in [156, 169, 173]:
        w = round(sqrt(55**2 - (174 - y) ** 2))
        im.line(619 - w, y, 619 + w, y, steel)
    # Telescope barrel and aperture ring pointing up the valley.
    for x in range(541, 611):
        for y in range(100, 165):
            dx, dy = 601 - x, 148 - y
            k = (dx + 0.65 * dy) / 1.4225
            t = dy - 0.65 * dx
            if 0 <= k <= 50 and abs(t) < (12 if k < 34 else 15):
                c = dark if t < 1 else steel if t < 6 else "547d99"
                if int(k) in (5, 6, 27, 28, 35, 46, 49):
                    c = "061428"
                if int(k) in (37, 48):
                    c = "90b9c9"
                im.put(x, y, c)
    im.line(556, 105, 599, 134, "8ebcd0")
    im.line(546, 125, 557, 104, "f6dbac")
    im.box(559, 174, 120, 3, dark)
    for x in range(560, 680, 8):
        im.box(x, 166, 1, 8, dark)
    im.line(559, 166, 678, 166, dark)
    im.line(559, 168, 678, 168, dark)
    for x, y in [(540, 161), (688, 136)]:
        im.box(x, y, 2, 242 - y, dark)
        im.line(x, y + 16, x - 11, 228, dark)
        im.line(x, y + 16, x + 11, 228, dark)
        for j in range(4):
            im.line(x - 4, y + j * 7 + 5, x + 5, y + j * 7 + 5, dark)
        im.glow(x, y, 9, "ff624e", 0.7)
        im.box(x - 1, y - 1, 3, 2, "ffb091")
    im.glow(535, 224, 26, "ffa659", 0.26)
    im.glow(594, 186, 27, "ffba6f", 0.14)


def horizon():
    w, h = 768, 312
    im = Pixels(w, h)
    rng = Random(2307)
    # Twilight and a band of stellar dust over the Doon valley.
    for y in range(h):
        for x in range(w):
            t = exp(-(((x - 527) / 245) ** 2))
            q = exp(-(((y - 173) / 96) ** 2))
            c = mix((5, 13, 33), (22, 60, 101), q)
            c = mix(c, (30, 161, 174), t * q * 0.86)
            c = mix(c, (253, 170, 121), t * exp(-(((y - 181) / 26) ** 2)) * 0.91)
            lane = y - 308 + x * 0.51 + 9 * sin(x * 0.042)
            fog = exp(-((lane / 39) ** 2)) * (
                0.23 + 0.08 * sin(x * 0.08 + y * 0.055) + rng.uniform(-0.05, 0.05)
            )
            c = mix(c, (95, 162, 204), fog * t)
            im.put(x, y, c)
    for _ in range(4800):
        x = rng.randrange(w)
        y = int(307 - x * 0.51 + rng.gauss(0, 19) + 10 * sin(x * 0.035))
        if 0 <= y < h and x > 250:
            im.put(x, y, mix(im.rows[y][x], (196, 226, 255), rng.uniform(0.05, 0.43)))
    for _ in range(1360):
        x, y = rng.randrange(w), rng.randrange(205)
        im.put(x, y, mix(im.rows[y][x], (211, 255, 255), rng.uniform(0.12, 0.74)))
    # Harvest moon with a softly mottled disc and thin strands of cloud.
    mx, my, r = 485, 97, 47
    im.glow(mx, my, 173, "f6b46d", 0.47)
    im.glow(mx, my, 82, "fff7aa", 0.92)
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y <= r * r:
                crater = sum(
                    exp(-((x - i) ** 2 + (y - j) ** 2) / a**2)
                    for i, j, a in [
                        (-18, 5, 12),
                        (28, -9, 13),
                        (-13, -25, 8),
                        (4, 11, 18),
                        (17, 28, 6),
                        (-29, -6, 6),
                    ]
                )
                im.put(
                    mx + x,
                    my + y,
                    mix(
                        (255, 246, 194),
                        (248, 158, 81),
                        0.12 * crater + 0.38 * (y / r + 1) / 2 + rng.random() * 0.04,
                    ),
                )
    for _ in range(86):
        x = rng.randrange(255, 760)
        y = rng.choice([117, 120, 141, 149, 155]) + rng.randrange(-3, 4)
        for k in range(rng.randrange(9, 87)):
            if x + k < w:
                im.put(
                    x + k,
                    y,
                    mix(im.rows[y][x + k], (255, 207, 146), rng.random() * 0.27),
                )
    # Draw remote crags with crumpled north faces and snow catching the sun.
    peaks = ridge(
        rng,
        [
            (0, 158),
            (199, 184),
            (273, 158),
            (296, 164),
            (348, 121),
            (358, 124),
            (399, 86),
            (441, 145),
            (473, 125),
            (498, 156),
            (539, 117),
            (588, 176),
            (684, 137),
            (743, 90),
            (768, 118),
        ],
        0.93,
    )
    for y in range(84, 231):
        for x, top in enumerate(peaks):
            if y < top:
                continue
            depth = y - top
            k = min(
                w - 6, max(5, x + int((y - 140) * 0.46 + 2 * sin(y * 0.28 + x * 0.05)))
            )
            sl = (peaks[k + 4] - peaks[k - 4]) / 8
            t = sl * 0.33 + 0.52 + rng.uniform(-0.1, 0.1)
            c = mix((22, 53, 94), (69, 126, 156), t)
            if depth < 2 or (
                y < 151 + 11 * sin(0.075 * x)
                and (depth < 7 + sl * 25 + rng.random() * 9)
            ):
                c = mix((85, 137, 182), (229, 222, 202), t)
            im.put(x, y, mix(c, (104, 159, 182), max(0, y - 158) / 90))
    for level, controls, tint in [
        (
            0,
            [
                (0, 200),
                (260, 213),
                (341, 167),
                (375, 183),
                (414, 142),
                (487, 195),
                (554, 164),
                (658, 197),
                (768, 132),
            ],
            "215376",
        ),
        (
            1,
            [
                (0, 198),
                (235, 167),
                (376, 223),
                (448, 198),
                (501, 224),
                (668, 163),
                (768, 150),
            ],
            "113759",
        ),
        (
            2,
            [
                (0, 162),
                (187, 193),
                (272, 231),
                (376, 211),
                (447, 246),
                (578, 215),
                (768, 199),
            ],
            "102843",
        ),
    ]:
        profile = ridge(rng, controls, 0.85)
        for x, top in enumerate(profile):
            for y in range(top, h):
                im.put(
                    x, y, mix(color(tint), (55, 116, 147), min(0.4, (y - top) / 176))
                )
            if rng.random() < 0.4:
                pine(im, rng, x, top, rng.randrange(2, 6 + level), tint)
    # Winding roads, villages and a ribbon of river in the distance.
    for i in range(66):
        x = 435 + round(39 * sin(i * 0.12) + 0.56 * i)
        y = 226 + i
        im.line(x, y, x + 2 + i // 5, y, "326887")
        if i % 3 == 1:
            im.line(x, y, x + 1 + i // 8, y, "e3ac80")
    for _ in range(950):
        x = rng.randrange(120, 570)
        y = round(242 + 14 * sin(x * 0.023) + rng.gauss(0, 9))
        if 205 < y < 290:
            im.put(x, y, rng.choice(["ffbb76", "ffe8b4", "97c2cf", "957965"]))
            if rng.random() < 0.28:
                im.glow(x, y, 5, "ffb157", 0.42)
    for x in range(w):
        for y in range(h):
            im.put(
                x,
                y,
                mix(im.rows[y][x], (4, 13, 32), 0.91 * max(0, min(1, (388 - x) / 179))),
            )
    station(im)
    fore = ridge(
        rng,
        [
            (0, 231),
            (138, 291),
            (265, 265),
            (372, 305),
            (473, 274),
            (529, 239),
            (677, 237),
            (768, 195),
        ],
        0.65,
    )
    for x, y in enumerate(fore):
        for k in range(y, h):
            im.put(
                x,
                k,
                "041021" if k - y > 6 else rng.choice(["0b2037", "0b2037", "0e2d48"]),
            )
    for _ in range(240):
        x = rng.randrange(w)
        if 508 < x < 681:
            continue
        size = int(4 + 28 * abs(x - 383) / 385 + rng.random() * 15)
        pine(im, rng, x, fore[x] + 5, size, "051427")
    for x, y, size in [
        (10, 305, 115),
        (34, 303, 65),
        (71, 309, 43),
        (510, 285, 77),
        (489, 284, 57),
        (704, 275, 85),
        (747, 253, 134),
        (725, 265, 92),
        (764, 284, 107),
    ]:
        pine(im, rng, x, y, size, "020b1a")
    for i in range(141):
        x = 636 - i
        y = 241 + int(i * 0.6 + 7 * sin(i * 0.14))
        if i % 3:
            im.put(x, y, "dd985e")
        if not i % 10:
            im.glow(x, y, 12, "ff832d", 0.6)
            im.box(x, y, 2, 2, "ffe4a0")
    return im.png()


if __name__ == "__main__":
    from pathlib import Path

    Path(__file__).with_name("horizon.png").write_bytes(horizon())
