"""Small, independently moving layers for the observatory and waterfront."""

from math import sin
from random import Random

HEADER_CSS = """
@keyframes track{
  0%,12%,100%{transform:rotate(32deg)}
  36%,48%{transform:rotate(50deg)}
  72%,81%{transform:rotate(22deg)}
}
@keyframes drift{to{transform:translateX(110px)}}
@keyframes twinkle{0%,54%,100%{opacity:.24}63%,75%{opacity:1}}
@keyframes trace{0%,16%{stroke-dashoffset:1}49%,80%{stroke-dashoffset:0}100%{stroke-dashoffset:-1}}
"""


def clouds():
    """Horizontal banks of backlit haze, at different depths."""
    rng = Random(97)
    for i, (x, y, width) in enumerate(
        [(350, 87, 99), (468, 140, 196), (646, 79, 151), (811, 119, 95)]
    ):
        yield f'<g transform="translate({x} {y})"><g style="animation:drift {27 + i * 6}s -{i * 5}s infinite ease-in-out alternate" shape-rendering="crispEdges">'
        for c, strength, offset in (("#8cc3e8", 0.16, 0), ("#ffd4a0", 0.36, 3)):
            strokes = []
            for _ in range(16):
                dx = rng.randrange(width - 9)
                dy = rng.randrange(-4, 4) * 2 + offset
                w = rng.randrange(8, min(57, width - dx))
                strokes.append(f"M{dx} {dy}h{w}v{rng.choice([1, 1, 2])}h-{w}Z")
            yield f'<path d="{"".join(strokes)}" fill="{c}" opacity="{strength}"/>'
        yield "</g></g>"


def telescope():
    # Rotate the entire optical assembly around the fixed trunnion in the dome.
    # The outer transform also provides the parked angle for the still frame.
    return """
    <g transform="translate(750 186)" shape-rendering="crispEdges">
      <path d="M-8 -4H7L15 18H-15Z" fill="#020c1e" stroke="#254569" stroke-width="2"/>
      <g transform="rotate(32)" style="animation:track 18s -2s infinite ease-in-out">
        <path d="M-7 -9H13V9H-7Z" fill="#031029" stroke="#355778"/>
        <path d="M-73 -13H-13L-5 -8V8L-13 13H-73Z" fill="#07172d" stroke="#020919" stroke-width="2"/>
        <path d="M-75 -12H-12L-6 -7H-75Z" fill="#619bbb"/>
        <path d="M-70 -11H-12" stroke="#caedf3" stroke-width="1.5"/>
        <path d="M-72 -6H-9V-2H-72Z" fill="#1e4466"/>
        <path d="M-70 7H-11V11H-70Z" fill="#030e21"/>
        <path d="M-83 -16H-52V16H-83Z" fill="#0e2441" stroke="#040c19" stroke-width="2"/>
        <path d="M-82 -15H-52V-10H-82Z" fill="#73a5b5"/>
        <path d="M-82 -10H-52V-4H-82Z" fill="#315775"/>
        <path d="M-82 3H-52V15H-82Z" fill="#06132b"/>
        <path d="M-55 -16V16M-50 -13V13M-26 -13V13M-15 -12V12" stroke="#021026" stroke-width="4"/>
        <path d="M-58 -16V16M-29 -12V12M-17 -12V12" stroke="#79abbd" stroke-width="1.4"/>
        <path d="M-84 -17V17" stroke="#ffdda3" stroke-width="3"/>
        <path d="M-79 -18V18" stroke="#06172c" stroke-width="4"/>
        <path d="M-84 -14V14" stroke="#edfcff" stroke-width="1.5"/>
        <path d="M-46 -14v-5h23v4h-19" fill="#051328" stroke="#678fac"/>
        <circle cx="-84" r="18" fill="url(#sun)" opacity=".35" style="animation:twinkle 8s infinite"/>
      </g>
      <circle r="10" fill="#06172e" stroke="#487397" stroke-width="2"/>
      <circle r="5" fill="#183958"/><circle r="2" fill="#ffca88"/>
    </g>"""


def night_sky():
    line = "M706 47L748 59 783 29 828 41 852 17 894 29"
    yield f'<path d="{line}" stroke="#96dbef" fill="none" opacity=".23"/>'
    yield f'<path class="moving" d="{line}" pathLength="1" stroke-dasharray="1" stroke="#baf7ff" fill="none" opacity=".5" style="animation:trace 15s infinite"/>'
    for i, (x, y) in enumerate(
        ((706, 47), (748, 59), (783, 29), (828, 41), (852, 17), (894, 29))
    ):
        yield f'<g transform="translate({x} {y})"><path d="M-5 0H5M0 -5V5" stroke="#bdf7ff" opacity=".55"/><circle r="1.9" fill="#fff2c7" style="animation:twinkle 6s -{i}s infinite"/></g>'


def road_lamps():
    # Sample the exact mountain road in landscape.py so the lights follow its turns.
    points = []
    for i in range(140, -1, -5):
        x = (636 - i) * 1.25
        y = (241 + int(i * 0.6 + 7 * sin(i * 0.14))) * 1.25
        points.append(
            f"{(140 - i) / 1.4:.2f}%" + f"{{transform:translate({x}" + f"px,{y}px)}}"
        )
    css = "@keyframes climb{" + "".join(points) + "}"
    lights = """
    <g class="moving" style="animation:climb 14s linear infinite">
      <circle r="14" fill="url(#sun)" opacity=".8"/>
      <path d="M-3 0H2" stroke="#fffdeb" stroke-width="2.5"/>
    </g>"""
    return css, lights


CITY_DEFS = """
    <linearGradient id="night" x2="0" y2="1">
      <stop stop-color="#040d22"/><stop offset=".23" stop-color="#122f5d"/>
      <stop offset=".42" stop-color="#4277a5"/><stop offset=".51" stop-color="#fdad7d"/>
      <stop offset="1" stop-color="#0b162b"/>
    </linearGradient>
    <radialGradient id="shore">
      <stop stop-color="#ffbc83" stop-opacity=".68"/><stop offset="1" stop-color="#b288a7" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="windows" x2="0" y2="1">
      <stop stop-color="#537eac"/><stop offset="1" stop-color="#112845"/>
    </linearGradient>
    <linearGradient id="shoot"><stop stop-color="white"/><stop offset="1" stop-color="#7af2ff" stop-opacity="0"/></linearGradient>
    <linearGradient id="lake" x2="0" y2="1">
      <stop stop-color="#235376"/><stop offset=".44" stop-color="#0b2a45"/><stop offset="1" stop-color="#071426"/>
    </linearGradient>
    <clipPath id="lot"><path d="M-18 -195H18V-6L.5 5.6 -18 2Z"/></clipPath>
    <g id="fir"><path fill="#052134" d="M-1 0v-3h-3l4 -10 4 10H1v3Z"/><path fill="#3a9c87" d="M-4 -3l4 -10 -1 8Z"/></g>
    <g id="carriage">
      <path d="M0 0H38V8H0Z" fill="#9dbbca"/><path d="M0 1H38V7H0Z" fill="#113453"/>
      <path d="M2 3.5H37" stroke="#ffdf94" stroke-width="3" stroke-dasharray="4 2"/>
      <path d="M0 7H38" stroke="#4defdf" stroke-width="1.5"/>
    </g>
    <clipPath id="track"><rect x="0" y="-14" width="817" height="38"/></clipPath>
    """

CITY_CSS = """
@keyframes drift{to{transform:translateX(110px)}}
@keyframes cross{from{transform:translateX(-154px)}to{transform:translateX(820px)}}
@keyframes ripple{from{transform:translateX(-6px);opacity:.17}to{transform:translateX(7px);opacity:.59}}
@keyframes office{0%,19%,76%,100%{opacity:.95}21%,74%{opacity:.22}}
@keyframes traceGraph{0%,10%{stroke-dashoffset:1}60%,100%{stroke-dashoffset:-.1}}
@keyframes rise{0%,1%{transform:translateY(var(--lift))}15%,87%{transform:translateY(0)}100%{transform:translateY(var(--lift))}}
"""


def reflections():
    """Chopped highlights directly below the lights on the opposite shore."""
    rng = Random(2026)
    for i in range(35):
        x = rng.randrange(960)
        color = rng.choice(["#ffbd7d", "#8bcafa", "#51ded2", "#f8acab"])
        d = []
        for j in range(rng.randrange(6, 23)):
            start = x + rng.randrange(-4, 5)
            d.append(f"M{start} {229 + j * 3}h{rng.randrange(1, 9)}")
        yield f'<path d="{"".join(d)}" stroke="{color}" stroke-width="1.6" opacity=".3" style="animation:ripple {2 + i % 3}s -{i * 0.37:.1f}s infinite ease-in-out alternate"/>'


def park(x, y, day):
    """Low ground cover keeps zero-contribution plots distinct from buildings."""
    if day % 11 in (2, 3):
        return ""
    if day % 5 == 0:
        return f'<path transform="translate({x} {y})" d="M-10 2l9 -6 10 2 -9 6z" fill="#257281" stroke="#358797" stroke-width=".7"/>'
    plants = '<path d="M-11 2l10 -6 12 2 -10 6z" fill="#155052"/>'
    if (day * 7) % 13 < 6:
        plants += '<use xlink:href="#fir" x="-3" y="1"/><use xlink:href="#fir" x="3" y="2" transform="scale(.72)"/>'
    return f'<g transform="translate({x} {y})">{plants}</g>'


def tower(day, x, y, height, count, roof, delay):
    """Facades and terraced roofs stay at full scale as each lot rises."""
    rng = Random(101 * day + 3)
    kind = rng.randrange(4)
    h = height
    face = ("url(#windows)", "#214a6a", "#29617a", "#24355b")[kind]
    shadow = ("#071730", "#0b2040", "#0c2b40", "#141b36")[kind]
    body = [
        f'<g transform="translate({x} {y})"><g clip-path="url(#lot)">',
        f'<g style="--lift:{h + 32}px;animation:rise 16s {delay:.2f}s cubic-bezier(.23,1,.32,1) infinite both">',
        f'<path fill="{face}" d="M-13.5 3L.5 5.6v-{h}l-14 -2.6Z"/>',
        f'<path fill="{shadow}" d="M.5 5.6L13.5 -3v-{h}l-13 8.6Z"/>',
        f'<path stroke="{roof}" opacity=".56" d="M.5 5.6v-{h}"/>',
    ]
    if kind in (0, 3):
        body.append(
            f'<path stroke="#0d2138" stroke-width="1.8" opacity=".6" d="M-10 3v-{h}M-5 4v-{h}"/>'
        )
    if kind == 2:
        body.append(f'<path stroke="{roof}" stroke-width="1.6" d="M11 -4v-{h - 5}"/>')
    # Use the same axonometric basis for every window as for its wall.
    for right in (False, True):
        pitch = 5 if kind != 1 else 7
        transform = (
            "matrix(.92 -.61 0 1 1 5)" if right else "matrix(1 .186 0 1 -13.5 3)"
        )
        body.append(f'<g transform="{transform}">')
        panes = {}
        for floor in range(6, h - 1, pitch):
            lit = rng.choice(["#82f6ec", "#b8daff", "#ffca80", "#ffedbb"])
            if kind == 1:
                panes.setdefault("#071931", []).append(f"M0 -{floor}h13v3H0z")
            for col in range(3):
                if rng.random() < (0.37 if right else 0.48):
                    continue
                tint = lit if col != 1 or rng.random() < 0.8 else "#ffeac4"
                w, wh = [(2, 3), (3.5, 2), (3, 2), (2.3, 2.5)][kind]
                panes.setdefault(tint, []).append(
                    f"M{1 + col * 4} -{floor}h{w}v{wh}h-{w}z"
                )
        for tint, path in panes.items():
            flicker = ""
            if right and tint == "#ffca80" and day % 3 == 1:
                flicker = (
                    f' style="animation:office {9 + day % 7}s -{day % 11}s infinite"'
                )
            body.append(f'<path fill="{tint}" d="{"".join(path)}"{flicker}/>')
        body.append("</g>")
    # A glowing crown, then one of four rooftop silhouettes.
    body.append(f'<g transform="translate(0 -{h})">')
    body.append(f'<path fill="{roof}" d="M-13.5 3l13 -8.6 14 2.6 -13 8.6z"/>')
    if kind == 2 or count >= 6:
        body.append(
            f'<path d="M-13 6L.5 9 13 .5" fill="none" stroke="{roof}" stroke-width="1.4"/>'
        )
    if count >= 6:
        body += [
            '<path d="M-9 1V-8L1 -6V3Z" fill="#33516d"/><path d="M1 3V-6L10 -12V-3Z" fill="#132a47"/>',
            f'<path d="M-9 -8L0 -14 10 -12 1 -6Z" fill="{roof}"/>',
            '<path d="M-7 -5L0 -4 8 -9" stroke="#a1fbff" fill="none"/>',
        ]
    elif kind in (1, 3):
        body.append(
            '<path d="M-7 1l6 -4 7 1 -6 4Z" fill="#1b394e"/><path d="M-4 0l4 -2" stroke="#d9f4ff"/>'
        )
    if count >= 9:
        body += [
            '<path d="M0 -11V-26M-3 -10L0 -23 3 -10" fill="#345373" stroke="#93b4c7" stroke-width=".8"/>',
            '<circle cy="-26" r="14" fill="url(#sun)"/>',
            '<circle cy="-26" r="2" fill="#ff8862" style="animation:shine 2s infinite"/>',
        ]
    body.append("</g></g></g></g>")
    return "".join(body)


def railway():
    """A light rail train runs on the front edge, clear of the calendar lots."""
    return """
    <g transform="translate(22 275) rotate(10.44)" clip-path="url(#track)">
      <path d="M0 0H820M0 11H820" stroke="#3b5970" stroke-width="1.4"/>
      <path d="M0 12H820" stroke="#91bebf" stroke-dasharray="1 13"/>
      <g transform="translate(384 0)" style="animation:cross 17s -8s linear infinite">
        <g transform="translate(0 2)">
          <use xlink:href="#carriage"/><use xlink:href="#carriage" x="40"/><use xlink:href="#carriage" x="80"/>
          <path d="M118 0h4l10 6v2h-14Z" fill="#76aec8"/>
          <path d="M120 1h2l7 4h-9Z" fill="#112e49"/>
          <circle cx="131" cy="6" r="14" fill="url(#sun)"/>
          <circle cx="131" cy="6" r="2" fill="#fffbd7"/>
          <path d="M132 5L168 2V9L132 7Z" fill="url(#shoot)" opacity=".35"/>
          <circle cx="1" cy="5" r="1.7" fill="#ff584b"/>
        </g>
      </g>
    </g>"""
