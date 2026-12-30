"""Run a blind trial using a synthetic preference for the larger painted area."""

import argparse, json, sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "blind-review" / "scripts")
)
from review import prepare, decode


def run(root):
    root.mkdir(parents=True)
    for name in ("circle", "square"):
        im = Image.new("RGB", (100, 80), "#172536")
        d = ImageDraw.Draw(im)
        (d.ellipse if name == "circle" else d.rectangle)(
            (26, 16, 73, 63), fill="#ffbb55"
        )
        im.save(root / (name + ".png"))
    private, public = root / "private", root / "deliveries"
    prepare(root / "circle.png", root / "square.png", private, public, (26, 16, 73, 63))
    for file in public.glob("*/votes.json"):
        votes = json.loads(file.read_text())
        for label in votes:
            with Image.open(file.with_name(label + ".png")) as strip:
                w = strip.width // 2
                counts = [
                    strip.crop((x, 0, x + w, strip.height))
                    .getchannel("R")
                    .histogram()[255]
                    for x in (0, w)
                ]
                votes[label] = (
                    "tie"
                    if counts[0] == counts[1]
                    else "right"
                    if counts[1] > counts[0]
                    else "left"
                )
        file.write_text(json.dumps(votes))
    decode(private, public)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    run(p.parse_args().output)
