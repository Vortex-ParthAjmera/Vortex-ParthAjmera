"""Render self-contained README artwork from Git Koi 1.1.1's public snapshot."""

import base64
import json
import sys
from collections import Counter
from datetime import date
from html import escape
from http.client import HTTPException, HTTPSConnection
from math import cos, hypot, sin, sqrt, tau
from pathlib import Path
from random import Random
from xml.etree import ElementTree

import scenery

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "v3"
MINT, ICE, DIM, GOLD = "#5aebcf", "#ecf6ff", "#9ab5cc", "#ffb681"
COLORS = ["#65ebd4", "#8dadff", "#ffb47e", "#d0a3ff", "#f4809b", "#ffdf86"]
DEFS = """
<linearGradient id="sky" x2=".8" y2="1">
<stop stop-color="#070e1d"/><stop offset="1" stop-color="#102944"/></linearGradient>
<linearGradient id="sea" x2="1" y2=".4">
<stop stop-color="#081629"/><stop offset=".7" stop-color="#0a343e"/><stop offset="1" stop-color="#092131"/></linearGradient>
<radialGradient id="aura">
<stop stop-color="#59fff0" stop-opacity=".38"/><stop offset="1" stop-color="#53a4ff" stop-opacity="0"/></radialGradient>
<radialGradient id="sun">
<stop stop-color="#fff7c7" stop-opacity=".85"/><stop offset=".4" stop-color="#ffab67" stop-opacity=".3"/><stop offset="1" stop-color="#ff9052" stop-opacity="0"/></radialGradient>
"""
CSS = """
text{font-family:'DejaVu Sans Mono',monospace}
@keyframes drive{0%{transform:translateX(0);opacity:0}4%,96%{opacity:1}100%{transform:translateX(800px);opacity:0}}
@keyframes shine{50%{opacity:.28}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes wave{from{transform:translateX(-800px)}to{transform:translateX(820px)}}
@keyframes bloom{0%{opacity:0;transform:scale(.2)}20%{opacity:.7}100%{opacity:0;transform:scale(1.5)}}
@keyframes shooting{0%,65%{opacity:0;transform:translate(0,0)}70%{opacity:1}85%,100%{opacity:0;transform:translate(-360px,140px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.moving{display:none!important}.still{display:inline!important}}
"""


def data(path, kind):
    return (
        "data:image/" + kind + ";base64," + base64.b64encode(path.read_bytes()).decode()
    )


AVATAR_TYPES = {
    "jpg": (b"\xff\xd8\xff", "jpeg"),
    "png": (b"\x89PNG\r\n\x1a\n", "png"),
    "webp": (b"RIFF", "webp"),
}


def fetch_avatar():
    """Use the stable account ID, never a versioned or authenticated URL."""
    server = HTTPSConnection("avatars.githubusercontent.com", timeout=15)
    try:
        server.request(
            "GET",
            "/u/230764683?s=200",
            headers={"User-Agent": "Vortex-ParthAjmera-profile"},
        )
        response = server.getresponse()
        if response.status != 200:
            raise ValueError(f"Avatar request returned {response.status}")
        body = response.read(1_048_577)
        if len(body) > 1_048_576:
            raise ValueError("Unexpected avatar size")
        for suffix, (signature, mime) in AVATAR_TYPES.items():
            if (
                response.headers.get_content_type() != "image/" + mime
                or not body.startswith(signature)
            ):
                continue
            if suffix == "webp" and body[8:12] != b"WEBP":
                continue
            return suffix, body
        raise ValueError("Unsupported avatar format")
    finally:
        server.close()


def refresh_avatar():
    try:
        suffix, body = fetch_avatar()
    except (OSError, HTTPException, ValueError) as error:
        print(f"Keeping the last GitHub portrait: {error}", file=sys.stderr)
        return
    (OUT / f"avatar.{suffix}").write_bytes(body)
    for old in AVATAR_TYPES:
        if old != suffix:
            (OUT / f"avatar.{old}").unlink(missing_ok=True)


def avatar():
    for suffix, (_, mime) in AVATAR_TYPES.items():
        file = OUT / f"avatar.{suffix}"
        if file.exists():
            return data(file, mime)
    raise FileNotFoundError("Run the renderer with --refresh-avatar")


def label(x, y, value, size=16, color=ICE, extra=""):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>{escape(str(value))}</text>'


def title(x, y, value):
    return label(x, y, value, 15, MINT, 'letter-spacing="2.5" font-weight="bold"')


def dot(x, y, radius, color, extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius}" fill="{color}" {extra}/>'


def rect(x, y, w, h, fill, r=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'


def card(name, height, desc, content, defs="", bg="sky", css=""):
    source = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 960 {height}" width="960" height="{height}" role="img">
<title>{escape(desc)}</title>
<defs>{DEFS}{defs}<clipPath id="frame">{rect(0, 0, 960, height, "white", 20)}</clipPath></defs>
<style>{CSS}{css}</style>
<g clip-path="url(#frame)">{rect(0, 0, 960, height, "url(#" + bg + ")")}
{"".join(content)}
</g></svg>"""
    root = ElementTree.fromstring(source)
    (OUT / (name + ".svg")).write_text(source + "\n", encoding="utf8")

    # Some browsers do not propagate media preferences into external SVGs.
    # Use real stills in <picture> as well as a media query in each drawing.
    ElementTree.register_namespace("", "http://www.w3.org/2000/svg")
    ElementTree.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    for parent in root.iter():
        for child in list(parent):
            if child.get("class") == "moving":
                parent.remove(child)
            elif child.get("class") == "still":
                child.set("display", "inline")
            elif child.tag.endswith("}style"):
                child.text = CSS.split("@keyframes")[0]
            elif "animation:" in child.get("style", ""):
                del child.attrib["style"]
    still = OUT / "still"
    still.mkdir(exist_ok=True)
    ElementTree.ElementTree(root).write(still / (name + ".svg"), encoding="utf-8")


def stars(height, count):
    rng = Random(42)
    for i in range(count):
        x, y = rng.randrange(960), rng.randrange(height)
        glow = (
            f'style="animation:shine {i % 6 + 3}s {-i % 7}s infinite"'
            if i % 9 == 0
            else ""
        )
        yield dot(
            x,
            y,
            rng.choice([0.6, 0.8, 1, 1.4]),
            rng.choice([DIM, "#668db5", ICE]),
            glow,
        )
        if i % 42 == 1:
            yield f'<path d="M{x - 5} {y}h10m-5 -5v10" stroke="#c6ffff" stroke-width=".7"/>'


def mountains(base, color, seed):
    rng = Random(seed)
    peaks = " ".join(
        f"{x},{base + int(13 * sin(x / 51) + 12 * sin(x / 26) + 5 * sin(x / 8)) - rng.randint(0, 10)}"
        for x in range(0, 981, 5)
    )
    return f'<polygon points="0,550 {peaks} 980,550" fill="{color}"/>'


def header():
    # Each octet describes a single row of an original, seven-pixel typeface.
    letters = {
        "P": "7e7f63637f7e606060",
        "A": "1c3e7763637f7f6363",
        "R": "7e7f63637f7c6e6763",
        "T": "7f7f1c1c1c1c1c1c1c",
        "H": "6363637f7f63636363",
        "J": "1f1f06060606667e3c",
        "M": "63777f7f6b63636363",
        "E": "7f7f60607c60607f7f",
    }
    defs = """
    <linearGradient id="ice" x2="0" y2="1"><stop stop-color="#fffcea"/><stop offset="1" stop-color="#c4ecff"/></linearGradient>
    <linearGradient id="ink" x2=".1" y2="1"><stop stop-color="#9ef9e9"/><stop offset="1" stop-color="#44dacf"/></linearGradient>
    <linearGradient id="sweep"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <linearGradient id="comet"><stop stop-color="#fff9e5"/><stop offset="1" stop-color="#baffff" stop-opacity="0"/></linearGradient>
    <pattern id="pixels" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="2.7" height="2.7" fill="white"/></pattern>
    <mask id="pixelate"><rect width="90" height="90" fill="url(#pixels)"/></mask>
    """
    scene = [
        f'<image width="960" height="390" style="image-rendering:pixelated" xlink:href="{data(ROOT / "scripts/horizon.png", "png")}"/>'
    ]
    climb, lights = scenery.road_lamps()
    scene.extend(scenery.clouds())
    scene.extend(scenery.night_sky())
    scene += [scenery.telescope(), lights]
    rng = Random(8)
    for i in range(46):
        x, y = rng.randrange(336, 944), rng.randrange(9, 140)
        if hypot(x - 606, y - 121) < 68:
            continue
        span = 5 if i % 7 == 0 else 1.8
        scene.append(
            f'<path transform="translate({x} {y})" d="M{-span} 0H{span} M0 {-span}V{span}" stroke="#d5fff7" stroke-width="1.3" opacity=".78" style="animation:shine {3 + i % 6}s -{i % 7}s infinite"/>'
        )
    for x, y, period, delay in [(610, 7, 6, 4), (920, 9, 7, 2)]:
        scene.append(
            f'<g transform="translate({x} {y})"><g class="moving" style="animation:shooting {period}s -{delay}s infinite linear"><path fill="url(#comet)" d="M0 0l110 -44 -110 46z"/>{dot(0, 1, 2, ICE)}</g></g>'
        )
    # Twin beacons and the lamps on the access road.
    for x, y in [(540, 161), (688, 136)] + [
        (636 - i, 241 + int(i * 0.6 + 7 * sin(i * 0.14))) for i in range(0, 115, 10)
    ]:
        scene.append(
            dot(
                x * 1.25,
                y * 1.25,
                3 if y < 200 else 1.9,
                "#fff6bb",
                f'style="animation:shine 3.6s -{x % 4}s infinite"',
            )
        )
    scene += [
        f'<g transform="translate(53 37)"><image width="48" height="48" mask="url(#pixelate)" xlink:href="{avatar()}"/></g>',
        label(117, 68, "@Vortex-ParthAjmera", 18, "#b3dfeb"),
        rect(336, 51, 9, 19, MINT, 0, 'style="animation:shine 1.8s infinite"'),
    ]
    for word, y, fill in [("PARTH", 111, "ice"), ("AJMERA", 201, "ink")]:
        path = ""
        for index, char in enumerate(word):
            for row, bits in enumerate(bytes.fromhex(letters[char])):
                for bit in range(7):
                    if bits & (64 >> bit):
                        path += f"M{53 + index * 64 + 8 * bit} {y + row * 8}h8v8h-8Z"
        defs += f'<path id="{word}" d="{path}"/><clipPath id="cut{word}"><use xlink:href="#{word}"/></clipPath>'
        scene += [
            f'<g shape-rendering="crispEdges"><use xlink:href="#{word}" fill="#165472" y="5"/><use xlink:href="#{word}" fill="url(#{fill})"/></g>',
            f'<g clip-path="url(#cut{word})"><path class="moving" d="M100 90h93l-80 200H20z" fill="url(#sweep)" opacity=".63" style="animation:wave 12s -5s linear infinite"/></g>',
        ]
    scene += [
        '<path d="M54 309h18m-9 -9v18m-5 -14l10 10m0 -10l-10 10" stroke="#ffbf76" stroke-width="2"/>',
        label(85, 315, "DEHRADUN  /  INDIA", 17, "#fff1d7", 'letter-spacing="2.1"'),
    ]
    card(
        "observatory",
        390,
        "Parth Ajmera · Dehradun, India · A Himalayan observatory at dusk",
        scene,
        defs,
        css=scenery.HEADER_CSS + climb,
    )


def pond(folder, days, day, total, *, compact=False):
    streak = 0
    for record in reversed(days):
        if not record["contribution_count"]:
            break
        streak += 1
    behavior = (
        (folder / "koi-line.txt")
        .read_text()
        .split(" · ")[0]
        .removesuffix(" today")
        .capitalize()
    )
    rng = Random(657)
    defs = """
    <radialGradient id="depth" cx=".68" cy=".45" r=".69">
      <stop stop-color="#115764"/><stop offset=".46" stop-color="#0a3548"/><stop offset="1" stop-color="#071629"/>
    </radialGradient>
    <linearGradient id="leaf" x2=".26" y2="1">
      <stop stop-color="#368979"/><stop offset="1" stop-color="#134549"/>
    </linearGradient>
    <linearGradient id="petal" x2="0" y2="1">
      <stop stop-color="#fff4d3"/><stop offset=".48" stop-color="#ffca93"/><stop offset="1" stop-color="#da6b53"/>
    </linearGradient>
    <linearGradient id="shaft" x2="0" y2="1"><stop stop-color="#76e8d8" stop-opacity=".1"/><stop offset="1" stop-color="#199db3" stop-opacity="0"/></linearGradient>
    <g id="pad">
      <path d="M0 0L38 -12A40 40 0 1 0 39 9Z" fill="url(#leaf)" stroke="#469a82" stroke-width="1.4"/>
      <path d="M-33 16Q-26 33 -7 34 M8 -37Q22 -35 32 -21" fill="none" stroke="#70b698" opacity=".5"/>
    """
    for a in range(34, 345, 27):
        defs += f'<path transform="rotate({a})" d="M0 0Q19 -4 36 0M11 -1l9 4M18 -2l7 -5" stroke="#73b69c" stroke-width=".65" opacity=".5" fill="none"/>'
    defs += '</g><g id="lotus">'
    for radius, n in [(32, 10), (24, 8), (16, 6)]:
        for k in range(n):
            defs += f'<path d="M0 0 Q-15 -14 0 -{radius} Q15 -14 0 0Z" fill="url(#petal)" stroke="#ffc78b" stroke-width=".55" transform="rotate({k * 360 / n + radius})"/>'
    defs += dot(0, 0, 6, "#ffea99") + "</g>"
    css = """
    @keyframes current{0%,100%{transform:translate(-8px,1px) rotate(-3deg)}50%{transform:translate(8px,-5px) rotate(3deg)}}
    @keyframes glint{0%,100%{opacity:.03;transform:translateX(-12px)}50%{opacity:.5;transform:translateX(9px)}}
    """
    p = []
    for x, w in [(540, 38), (597, 12), (645, 102), (790, 24), (835, 64)]:
        p.append(f'<path fill="url(#shaft)" d="M{x} 0h{w}l-230 350H{x - 275}Z"/>')
    for i in range(168):
        x, y = rng.randrange(334, 960), rng.randrange(370)
        p.append(
            dot(
                x,
                y,
                rng.choice([0.65, 0.9, 1, 1.7]),
                rng.choice(["#49a6af", "#8ed3c0", "#f1cb88"]),
                f'opacity=".{rng.randrange(2, 7)}"',
            )
        )
    for i in range(52):
        x, y = rng.randrange(335, 932), rng.randrange(334)
        p.append(
            rect(
                x,
                y,
                rng.randrange(3, 30),
                1.2,
                "#74cfc5",
                0.6,
                f'opacity=".2" style="animation:glint {4 + i % 5}s -{i % 6}s ease-in-out infinite"',
            )
        )
    for x, y in [(432, 94), (795, 268), (751, 40), (518, 310), (905, 156)]:
        p.append(f'<g transform="translate({x} {y}) scale(1 .6)">')
        for i in range(3):
            p.append(
                dot(
                    0,
                    0,
                    57,
                    "none",
                    f'stroke="#8ad3c4" opacity=".16" style="animation:bloom 8s {-i * 1.15 - x % 5}s infinite linear"',
                )
            )
        p.append("</g>")
    # Keep the central swimming lane clear, including at full adult size.
    for i, (x, y, r) in enumerate(
        [
            (391, 6, 48),
            (351, 30, 24),
            (460, 11, 31),
            (914, 13, 43),
            (858, -7, 21),
            (949, 57, 25),
            (954, 280, 54),
            (878, 339, 46),
            (939, 358, 45),
            (831, 307, 22),
            (365, 352, 48),
            (429, 338, 20),
        ]
    ):
        p.append(
            f'<g transform="translate({x} {y}) rotate({(x + y) % 360}) scale({r / 40:.2f})"><g style="animation:current {9 + i % 8}s -{i % 6}s infinite ease-in-out"><ellipse cy="6" rx="42" ry="42" fill="#041d2c" opacity=".58"/><use xlink:href="#pad"/></g></g>'
        )
    for x, y, scale in [(902, 295, 1.04), (420, 34, 0.84), (383, 327, 0.5)]:
        p += [
            dot(x, y, 61, "url(#sun)", 'opacity=".48"'),
            f'<g transform="translate({x} {y}) scale({scale})"><use xlink:href="#lotus" style="animation:current 12s -3s infinite ease-in-out"/></g>',
        ]
    for i, (x, y) in enumerate(
        [
            (530, 60),
            (555, 85),
            (780, 302),
            (751, 291),
            (444, 240),
            (844, 104),
            (348, 280),
        ]
    ):
        p.append(
            f'<g transform="translate({x} {y}) rotate({i * 78})"><path d="M-9 0 Q0 -8 10 0 Q0 8 -9 0" fill="#fdb579" opacity=".85" style="animation:current 9s -{i}s infinite ease-in-out"/></g>'
        )
    # Feeding and resting loops stay centered. The other paths need the full pond.
    calm = behavior in {"Surface feeding", "Rest", "Deep rest"}
    width = 832 if calm else 650
    height = width * 256 // 416
    cy = 181 if calm else 200
    for ext, cls, display in [("gif", "moving", "inline"), ("png", "still", "none")]:
        p.append(
            f'<image class="{cls}" display="{display}" x="{628 - width // 2}" y="{cy - height // 2}" width="{width}" height="{height}" style="image-rendering:pixelated" xlink:href="{data(folder / ("koi." + ext), ext)}"/>'
        )
    if compact:
        # Reframe the same pond above the numbers, at a useful reading size.
        p = [
            '<svg width="960" height="500" overflow="hidden">',
            '<g transform="translate(-475 -22) scale(1.52)">',
            *p,
            "</g></svg>",
            rect(0, 500, 960, 280, "#0b2031"),
            rect(40, 500, 880, 2, "#286365"),
            label(40, 600, f"{total:,}", 75, ICE, 'font-weight="bold"'),
            label(40, 649, "Lifetime contributions", 31, MINT),
            label(530, 600, streak, 75, ICE, 'font-weight="bold"'),
            label(530, 649, "Days in a row", 31, MINT),
            label(40, 731, day.strftime("Through %d %b %Y"), 30, "#b9d5de"),
        ]
    else:
        p += [
            title(38, 51, "GITHUB ACTIVITY"),
            label(36, 130, f"{total:,}", 68, ICE, 'font-weight="bold"'),
            label(39, 162, "Lifetime contributions", 18, MINT),
            rect(40, 190, 249, 1, "#356273"),
            label(
                39,
                235,
                f"{streak:,} days in a row" if streak != 1 else "1 active day",
                22,
                ICE,
                'font-weight="bold"',
            ),
            label(40, 307, day.strftime("Through %d %b %Y"), 16, "#b9d5de"),
        ]
    for i, record in enumerate(days[-14:]):
        n = record["contribution_count"]
        tint = "#24505c" if not n else MINT if n < 5 else GOLD
        if compact:
            p.append(rect(530 + 28 * i, 707, 21, 21, tint, 4))
        else:
            p.append(rect(40 + 18 * i, 255, 13, 13, tint, 3))
    card(
        "pond-compact" if compact else "pond",
        780 if compact else 362 if calm else 400,
        f"{total:,} lifetime GitHub contributions, {streak} consecutive days through {day}",
        p,
        defs,
        "depth",
        css,
    )


def language_groups(languages):
    groups = languages.most_common(5)
    if len(languages) > 5:
        groups.append(("Other", sum(languages.values()) - sum(v for _, v in groups)))
    return groups


def city(days, *, compact=False):
    rng = Random(37)
    counts = [d["contribution_count"] for d in days]
    peak = max(1, max(counts))
    first = (date.fromisoformat(days[0]["date"]).weekday() + 1) % 7
    defs = scenery.CITY_DEFS
    p = [
        *stars(195, 158),
        '<ellipse cx="607" cy="212" rx="590" ry="94" fill="url(#shore)"/>',
        '<g transform="translate(100 -6) scale(.8 .69)" opacity=".5">'
        + "".join(scenery.clouds())
        + "</g>",
        dot(785, 107, 112, "url(#sun)", 'opacity=".61"'),
        '<path d="M780 55A43 43 0 1 0 839 114A41 41 0 0 1 780 55Z" fill="#ffefc6"/>',
        '<path d="M670 6l-150 64 5 -4Z" fill="url(#shoot)" class="moving" style="animation:shooting 9s -7s infinite linear"/>',
        mountains(191, "#28547b", 13),
        mountains(206, "#173a5b", 54),
        mountains(224, "#0c263e", 8),
        rect(0, 226, 960, 230, "url(#lake)"),
    ]
    for i in range(160):
        x = rng.randrange(960)
        h = rng.randrange(4, 26)
        p.append(rect(x, 226 - h, rng.randrange(4, 16), h, "#0a1c34"))
        for k in range(3):
            y = rng.randrange(226 - h, 226)
            tint = rng.choice(["#f9be81", "#5cc8cd", "#80abe6"])
            p.append(rect(x + 2, y, 1.6, 1.2, tint))
        if i % 2 == 0:
            p.append(rect(x, 228, 2, rng.randrange(8, 86), tint, 1, 'opacity=".13"'))
    for i in range(360):
        x, y = rng.randrange(960), rng.randrange(228, 444)
        p.append(
            rect(
                x,
                y,
                rng.randrange(3, 27),
                1,
                rng.choice(["#50cbc2", "#ffd99b", "#3675aa"]),
                0,
                'opacity=".17"',
            )
        )
    p += [
        *scenery.reflections(),
        rect(0, 224, 960, 3, "#091f33"),
        '<path fill="#020d1d" d="M22 274L132 198 940 347V361L826 436 22 289Z"/>',
        '<path fill="#1b3750" d="M22 274L132 198 940 347 826 422Z"/>',
        '<path d="M23 274L826 422 940 347" fill="none" stroke="#75acc1" stroke-width="1.5"/>',
        '<path d="M35 271L825 417 930 348" fill="none" stroke="#ffca85" stroke-width="1.3" stroke-dasharray="6 8" opacity=".64"/>',
    ]
    towers = []
    # A pair of projected unit vectors for weeks and weekdays.
    for i, count in enumerate(counts):
        week, weekday = divmod(first + i, 7)
        x, y = 135 + 15 * week - 14 * weekday, 211 + 2.75 * week + 9 * weekday
        h = round(13 + 115 * sqrt(count / peak)) if count else 0
        roof = COLORS[1] if count < 3 else MINT if count < 9 else GOLD
        # Begin with a complete skyline. Stagger the next construction wave
        # across districts so the whole city never disappears at once.
        delay = (week % 20) * 0.5 + weekday * 0.25 - 13.6
        p.append(
            f'<path transform="translate({x} {y})" d="M-.5 -5.88L14.5 -3.12 .5 5.88 -14.5 3.12Z" fill="#14364a" stroke="#071c34" stroke-width="1.25"/>'
        )
        if count:
            item = scenery.tower(i, x, y, h, count, roof, delay)
        else:
            item = scenery.park(x, y, i)
        towers.append((y, item))
    p += [tower for _, tower in sorted(towers)]
    p.append(scenery.railway())
    # Moving headlights on the far-side road, reflected below the skyline.
    p.append('<g transform="translate(0 223)">')
    for i in range(8):
        tint = "#ff9661" if i % 2 else "#fff3d4"
        p.append(
            f'<g class="moving" style="animation:drive {13 + i % 4}s -{i * 3.22:.1f}s linear infinite {"reverse" if i % 2 else "normal"}">{dot(0, 0, 7, "url(#sun)")}{rect(-2, 0, 5, 1.6, tint, 1)}</g>'
        )
    p.append("</g>")
    if compact:
        p += [
            label(36, 52, "CONTRIBUTION CITY", 33, MINT, 'letter-spacing="3"'),
            label(
                36, 103, f"{sum(counts):,} contributions", 41, ICE, 'font-weight="bold"'
            ),
            label(36, 387, f"{sum(n > 0 for n in counts)} active days", 34, MINT),
            label(36, 429, f"Best day · {max(counts)}", 30, ICE),
        ]
        return p, defs
    p += [
        title(36, 44, "CONTRIBUTION CITY"),
        label(36, 80, f"{sum(counts):,} contributions  /  {len(days)} days", 17, ICE),
        label(
            36,
            393,
            f"{sum(n > 0 for n in counts)} active days",
            21,
            MINT,
            'font-weight="bold"',
        ),
        label(36, 424, f"{max(counts)} contributions on the busiest day", 16, DIM),
    ]
    return p, defs


def planet(index, count, radius, size, angle):
    """Orbit within a projected plane, counter-rotating each planet's local frame."""
    color = COLORS[index]
    period = round(30 * (radius / 128) ** 1.5, 2)
    defs = f'<clipPath id="disc{index}">{dot(0, 0, size, "white")}</clipPath>'
    defs += f'<radialGradient id="atmos{index}" cx=".32" cy=".22" r=".8"><stop stop-color="#fff" stop-opacity=".53"/><stop offset=".5" stop-color="{color}" stop-opacity="0"/><stop offset=".94" stop-color="#04122c" stop-opacity=".85"/><stop offset="1" stop-color="{color}" stop-opacity=".6"/></radialGradient>'
    content = [
        f'<g transform="scale(1 .54) rotate({angle})"><g style="animation:spin {period}s linear infinite">'
    ]
    for k in range(22):
        a = -0.035 * k
        content.append(
            dot(
                radius * cos(a),
                radius * sin(a),
                2.2 - k * 0.067,
                color,
                f'opacity="{0.72 - k * 0.03:.2f}"',
            )
        )
    content.append(
        f'<g transform="translate({radius} 0)"><g style="animation:spin {period}s linear infinite reverse"><g transform="rotate({-angle}) scale(1 1.85185)">'
    )
    content.extend(
        [dot(0, 0, size + 5, color, 'opacity=".09"'), dot(0, 0, size, color)]
    )
    content.append(
        f'<g clip-path="url(#disc{index})"><g transform="rotate({[13, -6, 24, -15, 29, -2][index]})">'
    )
    if index in (1, 2, 5):
        for k in range(-size, size, 4):
            content.append(
                f'<path d="M-33 {k}q28 12 66 0" fill="none" stroke="{"#fffbd5" if k % 3 else "#432a55"}" opacity=".46" stroke-width="{1.25 if k % 3 else 2.4}"/>'
            )
    else:
        rng = Random(index)
        for _ in range(11):
            x, y = rng.randrange(-size, size), rng.randrange(-size, size)
            r = rng.randrange(2, 8)
            content += [
                dot(x, y + 1, r, "#ffffff", 'opacity=".26"'),
                dot(x, y, r, "#1a4054", 'opacity=".29"'),
            ]
    content += [
        "</g></g>",
        dot(0, 0, size, f"url(#atmos{index})", f'stroke="{color}" stroke-width=".85"'),
    ]
    if index == 1:
        for d in [0, 3, 5]:
            content.append(
                f'<path transform="rotate(-15)" d="M-{size - 1} -5A{size + 15 - d} 9 0 1 0 {size - 1} -5" fill="none" stroke="#dae2ff" stroke-width="{2 if not d else 1}" opacity=".87"/>'
            )
    content.append(f'<g style="animation:spin {10 + index * 2}s linear infinite">')
    for n in range(count):
        a = n * tau / count
        content.append(
            dot(
                (size + 11) * cos(a),
                (size + 11) * sin(a),
                2.7,
                ICE,
                'class="moon" stroke="#405d77" stroke-width=".65"',
            )
        )
    content.append("</g></g></g></g></g></g>")
    return "".join(content), defs


# These public examples are drawn only while Git Koi still sees their repository IDs.
PROJECTS = {
    1262044568: "IMC Prosperity 4",
    1314804684: "NutriWorld",
    1327484891: "Kaizen DSA Dojo",
    1131822135: "Neural Task Manager",
    1342555132: "Smart Waste",
    1087315659: "Medicos AI",
    1121203702: "Bank Management",
}


def galaxy(repositories, *, compact=False):
    """Each language has a planet. Each white satellite represents a repository."""
    languages = Counter(repositories.values())
    examples = {}
    for repo, name in PROJECTS.items():
        if repo in repositories:
            examples.setdefault(repositories[repo], name)
    top = language_groups(languages)
    rng = Random(48)
    height = (816 + 100 * len(top)) if compact else 514
    cx, cy, scale = (480, 407, 1.42) if compact else (625, 248, 1)
    p = [
        '<g transform="translate(0 0)">'
        if compact
        else '<g transform="translate(315 0) scale(.68 1)">',
        *stars(710 if compact else height, 224),
        "</g>",
        f'<g transform="translate({cx} {cy}) scale({scale}) rotate(-11)">',
        '<ellipse rx="332" ry="192" fill="url(#aura)" opacity=".52"/>',
        '<ellipse rx="305" ry="156" fill="url(#dust)" opacity=".85"/>',
    ]
    # A faint spiral disk rotates much more slowly than its planets.
    p.append(
        '<g transform="scale(1 .54)"><g style="animation:spin 260s linear infinite">'
    )
    dust = {}
    for i in range(1250):
        r = rng.uniform(48, 304)
        a = i % 3 * tau / 3 + r / 86 + rng.gauss(0, 0.18)
        x, y = r * cos(a), r * sin(a)
        col = rng.choice(["#86baff", "#8ffff3", "#ffd19c", "#e2deff"])
        size = rng.choice([0.65, 1.05, 1.45])
        dust.setdefault((col, size), []).append(f"M{x:.1f} {y:.1f}h.1")
    for (col, size), paths in dust.items():
        p.append(
            f'<path d="{"".join(paths)}" stroke="{col}" stroke-linecap="round" stroke-width="{size * 1.7}" opacity="{size * 0.38:.2f}"/>'
        )
    p.append("</g></g>")
    defs = """
    <clipPath id="portrait"><circle r="35"/></clipPath>
    <radialGradient id="dust">
      <stop stop-color="#295985" stop-opacity="0"/>
      <stop offset=".72" stop-color="#5960cb" stop-opacity=".18"/>
      <stop offset="1" stop-color="#27506d" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="corona">
      <stop stop-color="#ffd488"/><stop offset=".37" stop-color="#ffc077" stop-opacity=".69"/>
      <stop offset=".57" stop-color="#ffa253" stop-opacity=".2"/><stop offset="1" stop-color="#cc6b39" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="tail"><stop stop-color="#ffeebb"/><stop offset="1" stop-color="#cbf6ff" stop-opacity="0"/></linearGradient>
    """
    planets = []
    for i, (_, count) in enumerate(top):
        r = 128 + i * (166 / max(1, len(top) - 1))
        p.append(
            f'<ellipse rx="{r}" ry="{r * 0.54}" fill="none" stroke="{COLORS[i]}" '
            'stroke-opacity=".4" stroke-width="1.1" stroke-dasharray="2 4"/>'
        )
        size = round(11 + 13 * sqrt(count / max(languages.values())))
        angle = [162, 295, 33, 215, 346, 104][i]
        sphere, shading = planet(i, count, r, size, angle)
        planets.append(sphere)
        defs += shading
    p += [
        dot(0, 0, 105, "url(#corona)"),
        '<g style="animation:spin 80s linear infinite">',
    ]
    for i in range(72):
        length = 12 if i % 9 == 0 else 6 if i % 3 == 0 else 3
        p.append(
            f'<path transform="rotate({i * 5})" d="M43 0h{length}" stroke="#ffd098" stroke-width="1.3" opacity=".72"/>'
        )
    p += [
        "</g>",
        dot(0, 0, 39, "#ffdc96"),
        f'<image x="-35" y="-35" width="70" height="70" clip-path="url(#portrait)" transform="rotate(11)" xlink:href="{avatar()}"/>',
        *planets,
        "</g>",
        '<g class="moving" style="animation:shooting 15s -10s infinite linear"><path d="M727 79l145 -54 -144 57Z" fill="url(#tail)"/><circle cx="727" cy="81" r="2.5" fill="#fff3db"/></g>',
    ]
    if compact:
        p += [
            label(45, 67, "REPOSITORY ORBITS", 35, MINT, 'letter-spacing="3"'),
            label(913, 67, f"{len(repositories)} repos", 34, ICE, 'text-anchor="end"'),
            rect(36, 729, 888, 2, "#35506a"),
        ]
    else:
        p += [
            title(36, 49, "REPOSITORY ORBITS"),
            label(
                36,
                97,
                f"{len(repositories)} public repos",
                25,
                ICE,
                'font-weight="bold"',
            ),
            label(36, 126, "by primary language", 17, DIM),
            rect(36, 146, 245, 1, "#335268"),
        ]
    for i, (lang, count) in enumerate(top):
        y = (805 + 100 * i) if compact else (182 + 54 * i)
        name = examples.get(lang, "")
        if compact:
            p += [
                dot(53, y - 10, 12, COLORS[i]),
                label(88, y, lang[:17], 31 if len(lang) > 14 else 34, ICE),
                label(458, y, count, 35, COLORS[i], 'text-anchor="end"'),
                label(915, y, name, 30, "#b1c7df", 'text-anchor="end"'),
            ]
        else:
            p += [
                dot(43, y - 6, 6.5, COLORS[i]),
                label(63, y, lang[:17], 18, ICE),
                label(
                    281, y, count, 19, COLORS[i], 'text-anchor="end" font-weight="bold"'
                ),
                label(63, y + 21, name, 14, "#a4bdd5"),
            ]
    p.append(
        label(
            46 if compact else 36,
            height - 38,
            "One moon per repo",
            29 if compact else 15,
            "#b0c8e3",
        )
    )
    card(
        "orbits-compact" if compact else "orbits",
        height,
        "Public repositories by language. " + ", ".join(f"{k} {v}" for k, v in top),
        p,
        defs,
    )


def activity(days, *, compact=False):
    skyline, city_defs = city(days, compact=compact)
    numbers = [d["contribution_count"] for d in days]
    recent = numbers[-90:]
    peak = max(1, max(recent))
    stats = [
        (sum(recent), "contributions"),
        (sum(n > 0 for n in recent), "active days"),
        (max(recent), "busiest day"),
        (f"{sum(recent) / len(recent):.1f}", "daily average"),
    ]
    if compact:
        p = [label(36, 71, "LAST 90 DAYS", 34, MINT, 'letter-spacing="3"')]
        for i, (value, caption) in enumerate(stats):
            x, y = 36 + 460 * (i % 2), 151 + 123 * (i // 2)
            p += [
                label(x, y, value, 60, MINT if i == 0 else ICE, 'font-weight="bold"'),
                label(x, y + 41, caption, 34, "#bad0e5"),
            ]
        left, top, step = 78, 374, 77
        tick_size, date_size, heat_y = 28, 31, 760
    else:
        p = [title(36, 40, "CONTRIBUTION ACTIVITY   /   LAST 90 DAYS")]
        for i, (value, caption) in enumerate(stats):
            x = 36 + 230 * i
            p += [
                label(x, 88, value, 31, MINT if i == 0 else ICE, 'font-weight="bold"'),
                label(x, 112, caption, 16, DIM),
            ]
        left, top, step = 38, 145, 40
        tick_size, date_size, heat_y = 12, 15, 341

    baseline = top + 3 * step

    def point(i):
        return (
            left + i * (922 - left) / (len(recent) - 1),
            baseline - (3 * step - 3) * recent[i] / peak,
        )

    for i in range(4):
        y = top + i * step
        p.append(rect(left, y, 922 - left, 1, "#23405b"))
        if i < 3:
            p.append(
                label(
                    left - 11,
                    y + tick_size // 2,
                    round(peak * (3 - i) / 3),
                    tick_size,
                    DIM,
                    'text-anchor="end"',
                )
            )
    path = "M" + " L".join(
        f"{x:.1f},{y:.1f}" for x, y in map(point, range(len(recent)))
    )
    defs = """<linearGradient id="fill" x2="0" y2="1"><stop stop-color="#65f3de" stop-opacity=".45"/><stop offset="1" stop-color="#39bdef" stop-opacity="0"/></linearGradient>"""
    p += [
        f'<path d="{path}V{baseline + 1}H{left}Z" fill="url(#fill)"/>',
        f'<path d="{path}" fill="none" stroke="#52deef" stroke-opacity=".12" stroke-width="10" stroke-linejoin="round"/>',
        f'<path d="{path}" fill="none" stroke="{MINT}" stroke-width="{6 if compact else 3}" stroke-linejoin="round"/>',
    ]
    p.append(
        f'<path class="moving" d="{path}" pathLength="1" stroke-dasharray=".09 1.1" '
        f'fill="none" stroke="#edffe0" stroke-linejoin="round" stroke-width="{6 if compact else 3}" '
        'style="animation:traceGraph 10s linear infinite"/>'
    )
    for i in [0, 30, 60, len(recent) - 1]:
        x, _ = point(i)
        day = date.fromisoformat(days[-len(recent) + i]["date"])
        anchor = "start" if i == 0 else "end" if i == len(recent) - 1 else "middle"
        p.append(
            label(
                x,
                baseline + (55 if compact else 28),
                day.strftime("%d %b"),
                date_size,
                DIM,
                f'text-anchor="{anchor}"',
            )
        )
    p.append(
        dot(
            *point(recent.index(max(recent))),
            10 if compact else 6,
            GOLD,
            'style="animation:shine 3s infinite"',
        )
    )
    if not compact and max(recent):
        peak_idx = recent.index(max(recent))
        peak_date = date.fromisoformat(days[peak_idx - len(recent)]["date"])
        px, py = point(peak_idx)
        tx = px + 15 if px < 480 else px - 15
        align = "start" if px < 480 else "end"
        p.append(
            label(
                tx,
                py + 4,
                peak_date.strftime("%d %b"),
                14,
                GOLD,
                f'text-anchor="{align}"',
            )
        )
    if compact:
        p.append(label(36, heat_y, "YEARLY HEATMAP", 31, MINT, 'letter-spacing="2"'))
    else:
        p.append(title(36, heat_y, "YEARLY HEATMAP"))
    first = (date.fromisoformat(days[0]["date"]).weekday() + 1) % 7
    palette = ["#192e48", "#235e71", "#238d95", "#33beaf", MINT]
    if compact:
        p.extend(
            [label(565, heat_y, "Less", 29, DIM), label(852, heat_y, "More", 29, DIM)]
        )
        for i, color in enumerate(palette):
            p.append(rect(655 + i * 37, heat_y - 24, 27, 25, color, 4))
    else:
        p.extend([label(703, 340, "Less", 14, DIM), label(888, 340, "More", 14, DIM)])
        for i, color in enumerate(palette):
            p.append(rect(759 + i * 24, 327, 17, 15, color, 3))
    for i, n in enumerate(numbers):
        w, d = divmod(first + i, 7)
        p.append(
            rect(
                36 + 16.8 * w,
                heat_y + 23 + 16.8 * d,
                13.7,
                13.7,
                palette[sum(n >= t for t in (1, 3, 5, 9))],
                3,
            )
        )
    # One image keeps both views in sync and ready on the same page load.
    content = [
        '<svg width="960" height="456" overflow="hidden">',
        rect(0, 0, 960, 456, "url(#night)"),
        *skyline,
        "</svg>",
        rect(36, 455, 888, 1, "#28506a"),
        '<g transform="translate(0 456)">',
        *p,
        "</g>",
    ]
    card(
        "activity-compact" if compact else "activity",
        456 + heat_y + 166,
        f"Contribution city · {sum(numbers)} contributions in {len(days)} days. "
        f"{sum(recent)} contributions over the last 90 days.",
        content,
        city_defs + defs,
        css=scenery.CITY_CSS,
    )


def timeline():
    records = [
        ("Nov 2026", "Doon Linux Club", "Founder and president", MINT, 0),
        ("Aug 2026", "CodeAnvil", "Founder", COLORS[1], 1),
        (
            "May–Jul 2026",
            "Google Student Ambassador",
            "Campus lead for #TeamGemini",
            GOLD,
            2,
        ),
        (
            "Sep–Oct 2025",
            "Astrophysics internship",
            "Dark matter literature review",
            GOLD,
            2,
        ),
        ("Jan 2025", "Shastra", "Co-founder and CFO", MINT, 0),
    ]
    p = [
        title(36, 44, "MILESTONES"),
        label(920, 44, "2025  /  2026", 16, DIM, 'text-anchor="end"'),
        rect(36, 67, 888, 1, "#274059"),
        f'<path d="M46 105V337" fill="none" stroke="{MINT}" stroke-width="3"/>',
        f'<path d="M46 139C46 159 68 143 68 163V267Q68 291 46 303" fill="none" stroke="{COLORS[1]}" stroke-width="3"/>',
        f'<path d="M68 179C68 197 90 191 90 216V279Q90 290 65 294" fill="none" stroke="{GOLD}" stroke-width="3"/>',
    ]
    for i, (when, what, role, tint, lane) in enumerate(records):
        x, y = 46 + lane * 22, 105 + i * 58
        p += [
            dot(x, y, 8, tint, 'stroke="#0c1c31" stroke-width="3"'),
            label(124, y + 6, when, 17, tint),
            label(295, y + 6, what, 18, ICE, 'font-weight="bold"'),
            label(921, y + 6, role, 16, DIM, 'text-anchor="end"'),
        ]
        if i < 4:
            p.append(rect(124, y + 29, 800, 1, "#1c344b"))
        p.append(
            f'<g transform="translate({x} {y})">'
            + dot(
                0,
                0,
                12,
                "none",
                f'class="moving" stroke="{tint}" stroke-width="2" style="animation:bloom 8s {i * -1.6}s linear infinite"',
            )
            + "</g>"
        )
    card("timeline", 382, "Career and community milestones, 2025–26", p)
    mobile = [rect(62, 86, 4, 688, "#34516b")]
    for i, (when, what, role, tint, _) in enumerate(records):
        y = 88 + 172 * i
        mobile.extend(
            [
                dot(64, y, 16, tint, 'stroke="#0c1c31" stroke-width="5"'),
                label(115, y - 19, when, 29, tint),
                label(115, y + 27, what, 41, ICE, 'font-weight="bold"'),
                label(115, y + 74, role, 33, DIM),
                f'<g transform="translate(64 {y})">'
                + dot(
                    0,
                    0,
                    24,
                    "none",
                    f'class="moving" stroke="{tint}" stroke-width="3" style="animation:bloom 8s {-i * 1.6}s infinite"',
                )
                + "</g>",
            ]
        )
    card("timeline-compact", 893, "Career and community milestones, 2025–26", mobile)


# Each group has a single 13-pixel glyph drawn on the same grid as the header.
GROUPS = [
    (
        "Languages",
        ["Python", "C", "C++", "Bash"],
        (
            "...#.....#...",
            "..#...#...#..",
            ".#....#....#.",
            "#....#......#",
            ".#...#.....#.",
            "..#.#.....#..",
            "...#.....#...",
        ),
    ),
    (
        "Web stack",
        ["TypeScript", "React", "Node.js", "Express"],
        (
            ".###########.",
            "#...........#",
            "#############",
            "#...........#",
            "#..##..###..#",
            "#..##..###..#",
            "#...........#",
            ".###########.",
        ),
    ),
    (
        "Systems",
        ["Linux", "Git", "Docker", "Kubernetes"],
        (
            ".###########.",
            ".#.#....##.#.",
            ".###########.",
            ".............",
            ".###########.",
            ".#.#....##.#.",
            ".###########.",
        ),
    ),
    (
        "Applied AI",
        ["Gemini", "Hugging Face", "Ollama", "n8n"],
        (
            "......#......",
            ".....###...#.",
            ".....###..###",
            "....#####..#.",
            "..#########..",
            "....#####....",
            ".#...###.....",
            "###..###.....",
            ".#....#......",
        ),
    ),
    (
        "AI coding",
        ["Claude Code", "Codex", "Gemini CLI", "OpenCode"],
        (
            "......#......",
            "....#####....",
            "..##.....##..",
            "..#.......#..",
            ".##..#.#..##.",
            ".##.......##.",
            "..##..##.##..",
            "....#####....",
        ),
    ),
    (
        "Dev tools",
        ["VS Code", "Cursor", "Antigravity", "Copilot"],
        (
            "...#.....#...",
            "....#...#....",
            ".###########.",
            "....#...#....",
            ".............",
            ".......###...",
            ".#######.###.",
            ".......###...",
        ),
    ),
    (
        "Next up",
        ["LangChain", "Qdrant", "LangGraph", "MLflow"],
        (
            ".###...###...",
            "...##....##..",
            "....##....##.",
            ".....##....##",
            "....##....##.",
            "...##....##..",
            ".###...###...",
        ),
    ),
]


def glyph(pattern, x, y, scale, color):
    cells = "".join(
        f"M{i} {j}h1v1h-1Z"
        for j, line in enumerate(pattern)
        for i, ch in enumerate(line)
        if ch == "#"
    )
    top = y - len(pattern) * scale / 2
    return f'<path d="{cells}" fill="{color}" transform="translate({x} {top}) scale({scale})"/>'


def tools():
    sources = json.loads((ROOT / "scripts/media/tools.json").read_text())
    css = """
    @keyframes pulse{0%,6%,100%{opacity:.07}2.5%{opacity:.5}}
    @keyframes hoverIcon{0%,8%,100%{transform:translateY(0)}3%{transform:translateY(-3px)}}
    @keyframes pass{0%{stroke-dashoffset:1;opacity:0}1%,10%{opacity:.9}13%,100%{stroke-dashoffset:-.1;opacity:0}}
    """
    description = ". ".join(
        f"{group} — {', '.join(names)}" for group, names, _ in GROUPS
    )
    palette = [MINT, "#91baff", "#ffbc83", "#d4adff", "#8df1d1", "#ffacb6", "#f3ce80"]
    defs = """
    <radialGradient id="pulse">
        <stop stop-color="#90fff1"/><stop offset="1" stop-color="#4c8cfd" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="shelf">
        <stop stop-color="#142e47"/><stop offset="1" stop-color="#0e2139"/>
    </linearGradient>"""
    for compact in [False, True]:
        stride = 286 if compact else 108
        canvas = []
        for row, (group, names, pattern) in enumerate(GROUPS):
            y = 15 + row * stride
            color = palette[row]
            future = row == len(GROUPS) - 1
            if future:
                canvas.append(
                    rect(
                        14,
                        y + 3,
                        932,
                        stride - 3,
                        "#15263a",
                        12,
                        'stroke="#9a8359" stroke-dasharray="4 6"',
                    )
                )
            elif row:
                canvas.append(rect(26, y, 908, 1, "#263e54"))
            if compact:
                canvas.extend(
                    [
                        glyph(pattern, 44, y + 48, 3.6, color),
                        label(111, y + 59, group, 36, color, 'font-weight="bold"'),
                    ]
                )
            else:
                canvas += [
                    glyph(pattern, 32, y + 54, 2.6, color),
                    label(81, y + 60, group, 18, color, 'font-weight="bold"'),
                    rect(217, y + 23, 1, 62, "#34516b"),
                    f'<path d="M218 {y + 45}h664" stroke="{color}" stroke-opacity=".19" stroke-dasharray="2 6"/>',
                    f'<path class="moving" d="M218 {y + 45}h664" pathLength="1" stroke-dasharray=".09 1.1" stroke="{color}" stroke-width="1.5" opacity="0" style="animation:pass 16s {row * 2.24 - 16:.2f}s linear infinite"/>',
                ]
            for j, name in enumerate(names):
                lag = row * 2.24 + 0.3 + j * 0.48 - 16
                if compact:
                    x, mid = 41 + 448 * (j % 2), y + 125 + 101 * (j // 2)
                    canvas.append(rect(x, mid - 43, 430, 86, "url(#shelf)", 14))
                    center, size = x + 49, 57
                    caption = label(x + 96, mid + 12, name, 35, ICE)
                else:
                    center, mid, size = 311 + j * 180, y + 43, 44
                    canvas.append(dot(center, mid, 33, "#10243d"))
                    caption = label(
                        center, y + 91, name, 17, ICE, 'text-anchor="middle"'
                    )
                canvas += [
                    dot(
                        center,
                        mid,
                        size,
                        "url(#pulse)",
                        f'opacity=".08" style="animation:pulse 16s {lag:.2f}s infinite"',
                    ),
                    f'<g transform="translate({center - size / 2} {mid - size / 2})"><g style="animation:hoverIcon 16s {lag:.2f}s infinite ease-in-out"><image width="{size}" height="{size}" xlink:href="{sources[name]}"/></g></g>',
                    caption,
                ]
        card(
            "tools-compact" if compact else "tools",
            stride * len(GROUPS) + 30,
            description,
            canvas,
            defs=defs,
            css=css,
        )


def main(snapshot, folder):
    info = json.loads(snapshot.read_text())
    if info["schema_version"] != 3 or info["account_id"] != 230764683:
        raise ValueError("Expected Parth’s Git Koi v3 snapshot")
    days = info["contribution_history"]["days"]
    last = date.fromisoformat(days[-1]["date"])
    if (
        len(days) < 90
        or (last - date.fromisoformat(days[0]["date"])).days != len(days) - 1
    ):
        raise ValueError("Incomplete calendar")
    repositories = {
        r["repository_id"]: r["primary_language"]
        for r in info["repositories"]
        if not r["is_fork"] and r["visibility"] == "public" and r["primary_language"]
    }
    OUT.mkdir(parents=True, exist_ok=True)
    header()
    timeline()
    tools()
    total = sum(d["contribution_count"] for d in days)
    for compact in (False, True):
        pond(folder, days, last, total, compact=compact)
        activity(days[-365:], compact=compact)
        galaxy(repositories, compact=compact)


if __name__ == "__main__":
    if "--refresh-avatar" in sys.argv[3:]:
        refresh_avatar()
    main(Path(sys.argv[1]), Path(sys.argv[2]))
