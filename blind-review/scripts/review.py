"""Check an inclusive change box, prepare two blind deliveries and decode votes."""

import argparse
import json
import secrets
import subprocess
from fractions import Fraction
from pathlib import Path
import numpy as np
from PIL import Image


def frames(path, start, count, size=None):
    if not path.is_file():
        raise ValueError("Local file required")
    if path.suffix.lower() == ".png":
        if count != 1 or start:
            raise ValueError("PNG needs one frame at offset zero")
        with Image.open(path) as image:
            if size and image.width * size[1] != image.height * size[0]:
                raise ValueError("Aspect mismatch")
            return np.array(
                image.convert("RGB").resize(
                    size or image.size, Image.Resampling.NEAREST
                )
            )[None], None
    info = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_streams",
                "-of",
                "json",
                str(path.resolve()),
            ]
        )
    )["streams"][0]
    fps = Fraction(info["r_frame_rate"])
    if fps <= 0 or fps != Fraction(info["avg_frame_rate"]):
        raise ValueError("Constant frame rate required")
    w, h = size or (info["width"], info["height"])
    if w * info["height"] != h * info["width"]:
        raise ValueError("Aspect mismatch")
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-threads",
            "1",
            "-filter_threads",
            "1",
            "-ss",
            str(float(start / fps)),
            "-i",
            str(path.resolve()),
            "-map",
            "0:v:0",
            "-frames:v",
            str(count),
            "-vf",
            f"scale={w}:{h}:flags=neighbor:in_color_matrix=bt709:out_color_matrix=bt709",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    return np.frombuffer(raw, np.uint8).reshape(count, h, w, 3), fps


def prepare(a, b, private, deliveries, box, start=0, count=1, topic="shape"):
    private, deliveries = private.resolve(), deliveries.resolve()
    if (
        private.exists()
        or deliveries.exists()
        or private.is_relative_to(deliveries)
        or deliveries.is_relative_to(private)
    ):
        raise ValueError("Use two separate new directories")
    if start < 0 or count < 1:
        raise ValueError("Invalid frame range")
    first, f = frames(a, 0, count)
    _, h, w, _ = first.shape
    second, g = frames(b, start, count, (w, h))
    x, y, r, s = box
    if not (0 <= x <= r < w and 0 <= y <= s < h) or (count > 1 and f != g):
        raise ValueError("Check inclusive bounds and frame rate")
    delta = np.any(first != second, axis=3)
    changed = int(delta.sum())
    if not changed or changed != delta[:, y : s + 1, x : r + 1].sum():
        raise ValueError("Identical inputs or changes outside box")
    indices = np.flatnonzero(delta.any(axis=(1, 2)))
    sample = indices[np.linspace(0, len(indices) - 1, min(3, len(indices)), dtype=int)]
    private.mkdir(parents=True)
    deliveries.mkdir(parents=True)
    key = {}
    for _ in range(2):
        name = secrets.token_hex(8)
        dest = deliveries / name
        dest.mkdir()
        rows = {}
        for i in sample:
            images = [Image.fromarray(arr[i]) for arr in (first, second)]
            for mode in ("full", "detail"):
                pair = (
                    images
                    if mode == "full"
                    else [
                        im.crop((x, y, r + 1, s + 1)).resize(
                            ((r - x + 1) * 4, (s - y + 1) * 4), Image.Resampling.NEAREST
                        )
                        for im in images
                    ]
                )
                for order in ("AB", "BA"):
                    label = secrets.token_hex(6)
                    rows[label] = [int(i), mode, order]
                    left, right = pair[:: 1 if order == "AB" else -1]
                    strip = Image.new(
                        "RGB", (left.width * 2 + 6, left.height), "#172536"
                    )
                    strip.paste(left)
                    strip.paste(right, (left.width + 6, 0))
                    strip.save(dest / (label + ".png"))
        # Two identical pairs shown twice check whether a reader can call a tie.
        for source in (first, second):
            image = Image.fromarray(source[sample[0]])
            for _ in range(2):
                label = secrets.token_hex(6)
                rows[label] = [int(sample[0]), "control", "tie"]
                strip = Image.new("RGB", (2 * w + 6, h), "#172536")
                strip.paste(image)
                strip.paste(image, (w + 6, 0))
                strip.save(dest / (label + ".png"))
        key[name] = rows
        (dest / "votes.json").write_text(
            json.dumps(dict.fromkeys(sorted(rows), ""), indent=2)
        )
        (dest / "TASK.md").write_text(
            f"Judge {topic}. Fill every entry with left, right or tie. Work independently."
        )
    (private / "key.json").write_text(json.dumps(key, indent=2))
    print(
        f"frames={count} changed={changed} outside=0 readers=2 strips={len(rows)} each"
    )
    return key


def decode(private, deliveries):
    key = json.loads((private / "key.json").read_text())
    results = []
    for name, rows in key.items():
        votes = json.loads((deliveries / name / "votes.json").read_text())
        if votes.keys() != rows.keys() or any(
            v not in ("left", "right", "tie") for v in votes.values()
        ):
            raise ValueError("Incomplete or invalid ballot")
        groups = {}
        for label, (i, mode, order) in rows.items():
            v = votes[label]
            if mode == "control":
                if v != "tie":
                    raise ValueError("Failed identical-pair control")
                continue
            groups.setdefault((i, mode), set()).add(
                "tie" if v == "tie" else order[int(v == "right")]
            )
        results.append(
            {k: next(iter(v)) if len(v) == 1 else "conflict" for k, v in groups.items()}
        )
    for n, row in enumerate(results, 1):
        for (i, mode), result in sorted(row.items()):
            print(f"reader={n} frame={i} {mode}={result}")
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    cmd = p.add_subparsers(dest="action", required=True)
    make = cmd.add_parser("prepare")
    for name in ("a", "b"):
        make.add_argument(name, type=Path)
    make.add_argument("--box", type=int, nargs=4, required=True)
    make.add_argument("--start", type=int, default=0)
    make.add_argument("--count", type=int, default=1)
    make.add_argument(
        "--topic",
        choices=["shape", "hand", "face", "light", "general"],
        default="shape",
    )
    for parser in (make, cmd.add_parser("decode")):
        parser.add_argument("private", type=Path)
        parser.add_argument("deliveries", type=Path)
    args = vars(p.parse_args())
    action = args.pop("action")
    try:
        (prepare if action == "prepare" else decode)(**args)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        p.error(str(error))
