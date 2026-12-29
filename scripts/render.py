"""Render self-contained README artwork from Git Koi 1.1.1's public snapshot."""

import base64
import json
import sys
from collections import Counter
from datetime import date
from html import escape
from math import cos, sin, sqrt, tau
from pathlib import Path
from random import Random
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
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
@keyframes shine{50%{opacity:.28}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes rise{0%,5%{transform:scaleY(.035)}20%,92%{transform:scaleY(1)}100%{transform:scaleY(.035)}}
@keyframes wave{from{transform:translateX(-800px)}to{transform:translateX(820px)}}
@keyframes bloom{0%{opacity:0;transform:scale(.2)}20%{opacity:.7}100%{opacity:0;transform:scale(1.5)}}
@keyframes shooting{0%,65%{opacity:0;transform:translate(0,0)}70%{opacity:1}85%,100%{opacity:0;transform:translate(-360px,140px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.moving{display:none!important}.still{display:inline!important}}
"""


def data(path, kind):
    return (
        "data:image/" + kind + ";base64," + base64.b64encode(path.read_bytes()).decode()
    )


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
        f"{x},{base + int(18 * sin(x / 51)) - rng.randint(0, 32)}"
        for x in range(0, 981, 14)
    )
    return f'<polygon points="0,550 {peaks} 980,550" fill="{color}"/>'


def header():
    # Five-bit rows of the custom dot-matrix wordmark.
    glyphs = {
        "P": [30, 17, 17, 30, 16, 16, 16],
        "A": [14, 17, 17, 31, 17, 17, 17],
        "R": [30, 17, 17, 30, 20, 18, 17],
        "T": [31, 4, 4, 4, 4, 4, 4],
        "H": [17, 17, 17, 31, 17, 17, 17],
        "J": [7, 2, 2, 2, 2, 18, 12],
        "M": [17, 27, 21, 21, 17, 17, 17],
        "E": [31, 16, 16, 30, 16, 16, 31],
    }
    defs = """<pattern id="mesh" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="4.4" height="4.4" rx=".8" fill="white"/></pattern>
<mask id="halftone"><rect width="240" height="250" fill="url(#mesh)"/></mask>
<linearGradient id="letters" x2="1" y2=".3"><stop stop-color="#abfff0"/><stop offset=".52" stop-color="#57ebd2"/><stop offset="1" stop-color="#86bcff"/></linearGradient>
<linearGradient id="scan"><stop stop-color="white" stop-opacity="0"/><stop offset=".5" stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient>"""
    parts = [
        *stars(220, 105),
        dot(145, 117, 195, "url(#aura)"),
        mountains(256, "#143450", 5),
        mountains(269, "#0a1c31", 1),
    ]
    parts.append(
        f'<image x="25" y="25" width="200" height="200" mask="url(#halftone)" xlink:href="{data(ROOT / "scripts/avatar.jpg", "jpeg")}"/>'
    )
    parts.append(
        '<path d="M20 42V20H42 M208 20H230V42 M20 208V230H42 M208 230H230V208" fill="none" stroke="#65ebd4" stroke-width="2"/>'
    )
    parts.append(label(270, 53, "~/vortex  $ whoami", 17, MINT))
    parts.append(
        rect(467, 38, 10, 18, MINT, 1, 'style="animation:shine 1.8s infinite"')
    )
    x = 270
    pixels = []
    for letter in "PARTH AJMERA":
        if letter == " ":
            x += 35
            continue
        for y, row in enumerate(glyphs[letter]):
            for bit in range(5):
                if row & (16 >> bit):
                    pixels.append(f"M{x + 10 * bit} {78 + 10 * y}h8.5v8.5h-8.5Z")
        x += 57
    defs += f'<path id="word" d="{"".join(pixels)}"/><clipPath id="type"><use xlink:href="#word"/></clipPath>'
    parts += [
        '<use xlink:href="#word" fill="url(#letters)"/>',
        '<g clip-path="url(#type)"><rect x="440" y="70" width="96" height="80" fill="url(#scan)" opacity=".65" class="moving" style="animation:wave 7s linear infinite"/></g>',
        label(270, 190, "CodeAnvil  /  Doon Linux Club", 22, ICE, 'font-weight="bold"'),
        label(270, 219, "Dehradun, India   ·   @Vortex-ParthAjmera", 16, DIM),
    ]
    card(
        "profile",
        250,
        "Parth Ajmera · CodeAnvil and Doon Linux Club · Dehradun, India",
        parts,
        defs,
    )


def pond(folder, languages, day, total):
    behavior = (
        (folder / "koi-line.txt")
        .read_text()
        .split(" · ")[0]
        .removesuffix(" today")
        .capitalize()
    )
    rng = Random(18)
    p = [dot(641, 170, 325, "url(#aura)"), '<g transform="translate(0 18)">']
    for i in range(86):
        x, y = rng.randrange(350, 960), rng.randrange(365)
        p.append(
            dot(
                x,
                y,
                rng.choice([1, 1.5, 2]),
                "#6ae0ca",
                f'opacity=".4" style="animation:shine {3 + i % 5}s {-i % 4}s infinite"',
            )
        )
    for x, y in [(448, 90), (815, 265), (740, 45), (533, 292)]:
        p.append(f'<g transform="translate({x} {y}) scale(1 .65)">')
        for i in range(3):
            p.append(
                dot(
                    0,
                    0,
                    48,
                    "none",
                    f'stroke="#72c4bd" opacity=".2" style="animation:bloom 7s {-i * 0.95 - x % 5}s infinite linear"',
                )
            )
        p.append("</g>")
    # Lily pads, branching veins and flowers sit beneath the transparent koi.
    for x, y, r in [
        (435, 0, 44),
        (383, 39, 21),
        (934, 286, 48),
        (872, 325, 31),
        (944, 356, 35),
        (901, 31, 26),
        (872, 1, 19),
        (399, 343, 31),
    ]:
        p.append(
            f'<g transform="translate({x} {y}) rotate({x % 175}) scale({r / 40})"><path d="M0 0L39 -9A40 40 0 1 0 39 9Z" fill="#14565a" stroke="#287574"/>'
        )
        p += [
            f'<path transform="rotate({a})" d="M0 0Q19 -4 36 0" stroke="#297471" fill="none"/>'
            for a in range(42, 340, 39)
        ]
        p.append("</g>")
    for x, y in [(897, 296), (419, 30)]:
        p.append(f'<g transform="translate({x} {y})">')
        p += [
            f'<ellipse cy="-10" rx="5" ry="11" fill="{GOLD if i % 2 else "#ffe3bd"}" transform="rotate({45 * i})"/>'
            for i in range(8)
        ]
        p.extend([dot(0, 0, 5, "#ff9357"), "</g>"])
    p += [
        title(42, 53, "GITHUB ACTIVITY"),
        label(39, 126, f"{total:,}", 56, ICE, 'font-weight="bold"'),
        label(43, 162, "Lifetime contributions", 19, MINT),
        rect(43, 192, 242, 1, "#306067"),
        label(42, 228, "Language pigments", 17, ICE),
        label(43, 322, day.strftime("Through %d %b %Y"), 15, DIM),
    ]
    for i, (lang, _) in enumerate(languages.most_common(6)):
        p.append(rect(43 + i * 42, 248, 35, 15, COLORS[i], 4))
    p.append("</g>")
    # Feeding and resting loops stay at the center. Cruising needs the full pond.
    width = 832 if behavior in {"Surface feeding", "Rest", "Deep rest"} else 650
    height = width * 256 // 416
    for ext, cls, display in [("gif", "moving", "inline"), ("png", "still", "none")]:
        p.append(
            f'<image class="{cls}" display="{display}" x="{628 - width // 2}" y="{200 - height // 2}" width="{width}" height="{height}" style="image-rendering:pixelated" xlink:href="{data(folder / ("koi." + ext), ext)}"/>'
        )
    card(
        "pond",
        400,
        f"{total:,} lifetime GitHub contributions through {day}",
        p,
        bg="sea",
    )


def city(days):
    rng = Random(37)
    counts = [d["contribution_count"] for d in days]
    peak = max(1, max(counts))
    first = (date.fromisoformat(days[0]["date"]).weekday() + 1) % 7
    defs = """<linearGradient id="night" x2="0" y2="1">
    <stop stop-color="#050d20"/><stop offset=".54" stop-color="#163462"/><stop offset="1" stop-color="#081529"/></linearGradient>
    <linearGradient id="windows" x2="0" y2="1">
    <stop stop-color="#2c6591"/><stop offset="1" stop-color="#101c42"/></linearGradient>
"""
    p = [
        *stars(266, 213),
        dot(822, 88, 120, "url(#sun)"),
        dot(822, 88, 43, "#fff0c2"),
        dot(806, 72, 8, "#ffe0a0"),
        dot(830, 104, 11, "#ffe4aa"),
        dot(842, 89, 4, "#ffe4aa"),
        '<path d="M695 11l-110 41" stroke="#cfe9ff" stroke-width="1.6" class="moving" style="animation:shooting 9s infinite linear"/>',
        mountains(234, "#162c51", 13),
        mountains(264, "#11243f", 54),
        mountains(290, "#0b1830", 8),
        title(36, 45, "CONTRIBUTION CITY"),
        label(34, 101, f"{sum(counts):,}", 48, ICE, 'font-weight="bold"'),
        label(36, 128, f"contributions  /  {len(days)} days", 17, DIM),
    ]
    # Sort back to front along the depth axis. Each week advances to the right.
    towers = []
    for i, count in enumerate(counts):
        week, weekday = divmod(i + first, 7)
        x, y = 130 + 15 * week - 15 * weekday, 226 + 2.75 * week + 7 * weekday
        h = round(9 + 121 * sqrt(count / peak)) if count else 3
        roof = (
            "#1d455b"
            if not count
            else COLORS[1]
            if count < 3
            else MINT
            if count < 9
            else GOLD
        )
        sides = "#11243d" if not count else "url(#windows)"
        delay = week * 0.055 + weekday * 0.08
        p.append(
            f'<path transform="translate({x} {y})" fill="#1d455b" stroke="#0d2139" d="M-15 0l15 -5 15 5 -15 5z"/>'
        )
        tower = [
            f'<g transform="translate({x} {y})"><g style="animation:rise 13s {delay - 1:.2f}s cubic-bezier(.23,1,.32,1) infinite both">',
            f'<path fill="{sides}" d="M-14 0l14 5v-{h}l-14 -5z"/>',
            f'<path fill="#09152b" d="M0 5l14 -5v-{h}l-14 5z"/>',
        ]
        if count:
            for j in (-10, -4, 3, 9):
                tint = rng.choice(["#ffe299", "#8fffe0", "#9ac1fa"])
                if rng.random() < 0.75:
                    for floor in range(rng.randint(8, 16), h - 2, 7):
                        if rng.random() < 0.57:
                            tower.append(rect(j, 3 - floor, 2.5, 3.4, tint))
            if count >= 9:
                tower.append(
                    f'<path d="M0 -{h}v-16" stroke="#8bd7ff"/>'
                    + dot(
                        0,
                        -h - 16,
                        2.7,
                        "#ff987c",
                        'style="animation:shine 2s infinite"',
                    )
                )
        tower.append(f'<path fill="{roof}" d="M-14 -{h}l14 -5 14 5 -14 5z"/></g></g>')
        towers.append((y, "".join(tower)))
    p += [tower for _, tower in sorted(towers)]
    p += [
        label(
            36,
            391,
            f"{sum(n > 0 for n in counts)} active days",
            21,
            MINT,
            'font-weight="bold"',
        ),
        label(36, 421, f"Peak day   {max(counts)} contributions", 16, DIM),
    ]
    return p, defs


def galaxy(languages):
    # Keep the legend still. Inverse scaling restores round planets on elliptical tracks.
    rng = Random(48)
    p = [
        *stars(425, 220),
        title(36, 47, "REPOSITORY ORBITS"),
        label(
            36,
            96,
            f"{sum(languages.values())} repositories",
            23,
            ICE,
            'font-weight="bold"',
        ),
        label(36, 123, "by primary language", 16, DIM),
        '<g transform="translate(618 209) rotate(-11)">',
        '<ellipse rx="335" ry="185" fill="url(#aura)" opacity=".48"/>',
    ]
    for i in range(670):
        r = rng.uniform(38, 302)
        a = i % 3 * tau / 3 + r / 82 + rng.gauss(0, 0.15)
        p.append(
            dot(
                r * cos(a),
                r * sin(a) * 0.54,
                rng.choice([0.7, 1, 1.4]),
                rng.choice(COLORS[:3]),
                f'opacity="{rng.choice([0.2, 0.4, 0.6])}"',
            )
        )
    defs = '<clipPath id="portrait"><circle r="35"/></clipPath>'
    top = languages.most_common(5)
    if len(languages) > 5:
        top.append(("Other", sum(languages.values()) - sum(v for _, v in top)))
    for i, (lang, count) in enumerate(top):
        r = 128 + i * (177 / max(1, len(top) - 1))
        p.append(
            f'<ellipse rx="{r}" ry="{r * 0.54}" fill="none" stroke="#97d8e8" stroke-opacity=".45" stroke-dasharray="3 6"/>'
        )
    p += [
        dot(0, 0, 92, "url(#sun)"),
        dot(0, 0, 39, "#ffe09d"),
        f'<image x="-35" y="-35" width="70" height="70" clip-path="url(#portrait)" transform="rotate(11)" xlink:href="{data(ROOT / "scripts/avatar.jpg", "jpeg")}"/>',
    ]
    for i, (lang, count) in enumerate(top):
        color = COLORS[i]
        r = 128 + i * (177 / max(1, len(top) - 1))
        size = round(9 + 12 * sqrt(count / max(languages.values())))
        period = 24 + i * 11
        angle = [165, 307, 38, 218, 353, 104][i]
        defs += f'<radialGradient id="planet{i}" cx=".28" cy=".24" r=".8"><stop stop-color="#ffffff"/><stop offset=".35" stop-color="{color}"/><stop offset=".75" stop-color="{color}"/><stop offset="1" stop-color="#203752"/></radialGradient>'
        p += [
            f'<g transform="scale(1 .54) rotate({angle})"><g style="animation:spin {period}s linear infinite"><g transform="translate({r} 0)"><g style="animation:spin {period}s linear infinite reverse"><g transform="rotate({-angle}) scale(1 1.85185)">',
            dot(0, 0, size + 6, color, 'opacity=".08"'),
            dot(0, 0, size, f"url(#planet{i})"),
        ]
        if i == 1:
            p.append(
                f'<ellipse rx="{size + 12}" ry="6" fill="none" stroke="#cbe0ff" stroke-width="3" transform="rotate(-16)"/>'
            )
        p.append(f'<g style="animation:spin {8 + i * 2}s linear infinite">')
        for n in range(min(count, 10)):
            a = n * tau / min(count, 10)
            p.append(dot((size + 10) * cos(a), (size + 10) * sin(a), 2.5, ICE))
        p.append("</g></g></g></g></g></g>")
    p.append("</g>")
    for i, (lang, count) in enumerate(top):
        y = 173 + i * 37
        p += [
            dot(44, y - 6, 6, COLORS[i]),
            label(64, y, lang[:18], 17),
            label(
                284,
                y,
                f"{count / sum(languages.values()):.0%}",
                17,
                COLORS[i],
                'text-anchor="end"',
            ),
        ]
    p.append(
        label(
            36, 400, "Public, non-fork repositories with a detected language", 14, DIM
        )
    )
    card(
        "orbits",
        425,
        "Primary languages by repository count. "
        + ", ".join(f"{k} {v}" for k, v in top),
        p,
        defs,
    )


def activity(days):
    skyline, city_defs = city(days)
    numbers = [d["contribution_count"] for d in days]
    recent = numbers[-90:]
    peak = max(1, max(recent))
    p = [title(36, 40, "CONTRIBUTION ACTIVITY   /   LAST 90 DAYS")]
    for i, (value, caption) in enumerate(
        [
            (sum(recent), "contributions"),
            (sum(n > 0 for n in recent), "active days"),
            (max(recent), "busiest day"),
            (f"{sum(recent) / 90:.1f}", "daily average"),
        ]
    ):
        x = 36 + 230 * i
        p += [
            label(x, 88, value, 31, MINT if i == 0 else ICE, 'font-weight="bold"'),
            label(x, 112, caption, 16, DIM),
        ]
    for i in range(4):
        p.append(rect(38, 145 + i * 40, 884, 1, "#23405b"))
    path = "M" + " L".join(
        f"{38 + i * 884 / (len(recent) - 1):.1f},{265 - 117 * n / peak:.1f}"
        for i, n in enumerate(recent)
    )
    defs = """<linearGradient id="fill" x2="0" y2="1"><stop stop-color="#65f3de" stop-opacity=".45"/><stop offset="1" stop-color="#39bdef" stop-opacity="0"/></linearGradient>"""
    p += [
        f'<path d="{path}V266H38Z" fill="url(#fill)"/>',
        f'<path d="{path}" fill="none" stroke="#52deef" stroke-opacity=".12" stroke-width="10" stroke-linejoin="round"/>',
        f'<path d="{path}" fill="none" stroke="{MINT}" stroke-width="3" stroke-linejoin="round"/>',
    ]
    for i in [0, 30, 60, len(recent) - 1]:
        x = 38 + i * 884 / (len(recent) - 1)
        day = date.fromisoformat(days[-len(recent) + i]["date"])
        anchor = "start" if i == 0 else "end" if i == len(recent) - 1 else "middle"
        p.append(
            label(x, 293, day.strftime("%d %b"), 15, DIM, f'text-anchor="{anchor}"')
        )
    p.append(
        dot(
            38 + recent.index(max(recent)) * 884 / (len(recent) - 1),
            265 - 117 * max(recent) / peak,
            6,
            GOLD,
            'style="animation:shine 3s infinite"',
        )
    )
    p.append(
        label(36, 341, f"{sum(numbers):,} contributions in {len(days)} days", 18, ICE)
    )
    first = (date.fromisoformat(days[0]["date"]).weekday() + 1) % 7
    for i, n in enumerate(numbers):
        w, d = divmod(first + i, 7)
        p.append(
            rect(
                36 + 16.8 * w,
                364 + 16.8 * d,
                13.7,
                13.7,
                ["#1b324b", "#226274", "#208e98", "#38c6b7", MINT][
                    sum(n >= t for t in (1, 3, 5, 9))
                ],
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
        "activity",
        456 + 507,
        f"Contribution city · {sum(numbers)} contributions in {len(days)} days. "
        f"{sum(recent)} contributions over the last 90 days.",
        content,
        city_defs + defs,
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
    languages = Counter(
        {
            r["repository_id"]: r["primary_language"]
            for r in info["repositories"]
            if not r["is_fork"]
            and r["visibility"] == "public"
            and r["primary_language"]
        }.values()
    )
    OUT.mkdir(exist_ok=True)
    header()
    pond(folder, languages, last, sum(d["contribution_count"] for d in days))
    activity(days[-365:])
    galaxy(languages)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
