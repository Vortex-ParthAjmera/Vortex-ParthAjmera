"""Check the profile before publishing. Only the Python standard library is needed."""

import base64
import json
import re
from xml.etree import ElementTree as ET

from render import OUT, ROOT, avatar


def check():
    readme = (ROOT / "README.md").read_text()
    sources = re.findall(r'(?:src|srcset)="([^"]+)"', readme)
    prefix = OUT.relative_to(ROOT).as_posix() + "/"
    if not sources or any(not src.startswith(prefix) for src in sources):
        raise ValueError(f"All artwork must come from {prefix}")
    icons = json.loads((ROOT / "scripts/media/tools.json").read_text())
    summaries = {
        key: set()
        for key in ("midnight-city", "tools", "pond", "solar-system", "timeline")
    }
    for card in summaries:
        for version in ("", "still/"):
            sizes = ("",) if card == "solar-system" else ("", "-compact")
            for size in sizes:
                expected = f"{prefix}{version}{card}{size}.svg"
                if expected not in sources:
                    raise ValueError(f"Missing README artwork reference {expected}")
    portrait = avatar()
    for name in sources:
        path = ROOT / name
        if not path.resolve().is_relative_to(OUT.resolve()):
            raise ValueError(f"Unexpected artwork path {name}")
        root = ET.parse(path).getroot()
        if root.find("{*}title") is None:
            raise ValueError(f"Missing title in {name}")
        links = [el.get("{http://www.w3.org/1999/xlink}href", "") for el in root.iter()]
        for link in links:
            if not link or link.startswith("#"):
                continue
            if not link.startswith("data:image/"):
                raise ValueError(f"Expected self-contained asset in {name}")
            base64.b64decode(link.split(",", 1)[1], validate=True)
        card = path.stem.removesuffix("-compact")
        if card in {"observatory", "solar-system"} and portrait not in links:
            raise ValueError(f"Missing current GitHub portrait in {name}")
        if "still" in path.parts and (
            "animation:" in path.read_text()
            or any(link.startswith("data:image/gif") for link in links)
        ):
            raise ValueError(f"Still card contains motion in {name}")
        if card in summaries:
            summaries[card].add(root.findtext("{*}title"))
        if card == "midnight-city":
            labels = " ".join(el.text or "" for el in root.findall(".//{*}text"))
            if not (
                labels.index("CONTRIBUTION CITY")
                < labels.index("LAST 90 DAYS")
                < labels.index("YEARLY HEATMAP")
            ):
                raise ValueError(f"Unexpected section order in {name}")
            if "still" not in path.parts and "animation:rise " not in path.read_text():
                raise ValueError(f"Missing tower animation in {name}")
        if card == "solar-system":
            labels = [el.text or "" for el in root.findall(".//{*}text")]
            shares = [value for value in labels if value.endswith("%")]
            tracks = root.findall('.//{*}ellipse[@stroke-dasharray="4 4"]')
            if "REPOSITORY ORBITS" not in labels or len(shares) != len(tracks):
                raise ValueError(f"Missing language percentages or orbits in {name}")
            if "still" not in path.parts and "animation:spin " not in path.read_text():
                raise ValueError(f"Missing planet animation in {name}")
        if card == "doon-linux-club" and not any(
            link.startswith("data:image/webp;base64,") for link in links
        ):
            raise ValueError("Missing club homepage screenshot")
        if card == "tools":
            labels = {el.text for el in root.findall(".//{*}text")}
            if not set(icons).issubset(labels) or not set(icons.values()).issubset(
                links
            ):
                raise ValueError(f"Missing skills or logos in {name}")
    if any(len(titles) != 1 for titles in summaries.values()):
        raise ValueError("Desktop and compact artwork disagree")
    if not (
        sources.index(prefix + "doon-linux-club.svg")
        < sources.index(prefix + "pond.svg")
        < sources.index(prefix + "midnight-city.svg")
        < sources.index(prefix + "solar-system.svg")
        < sources.index(prefix + "tools.svg")
    ):
        raise ValueError(
            "Expected the club preview, pond, city, solar system and skills in that order"
        )
    print(
        f"Verified {len(sources)} image references, {len(icons)} skills, city, chart, motion alternatives and both avatars."
    )


if __name__ == "__main__":
    check()
