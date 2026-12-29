"""Check the profile before publishing. Only the Python standard library is needed."""

import base64
import re
from xml.etree import ElementTree as ET

from render import OUT, ROOT, avatar


def check():
    readme = (ROOT / "README.md").read_text()
    sources = re.findall(r'(?:src|srcset)="([^"]+)"', readme)
    if not sources or any(not src.startswith("assets/") for src in sources):
        raise ValueError("Expected local artwork")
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
        if path.stem in {"observatory", "orbits"} and portrait not in links:
            raise ValueError(f"Missing current GitHub portrait in {name}")
        if "still" in path.parts and (
            "animation:" in path.read_text()
            or any(link.startswith("data:image/gif") for link in links)
        ):
            raise ValueError(f"Still card contains motion in {name}")
    activity = (OUT / "activity.svg").read_text()
    if not (
        readme.index("assets/pond.svg")
        < readme.index("assets/activity.svg")
        < readme.index("<details>")
        and activity.index("CONTRIBUTION CITY") < activity.index("LAST 90 DAYS")
    ):
        raise ValueError("Unexpected activity order")
    print(
        f"Verified {len(sources)} image references, embedded assets, motion alternatives and both avatar placements."
    )


if __name__ == "__main__":
    check()
