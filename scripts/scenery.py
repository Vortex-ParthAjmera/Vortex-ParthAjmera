"""Small, independently moving layers for the observatory."""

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
