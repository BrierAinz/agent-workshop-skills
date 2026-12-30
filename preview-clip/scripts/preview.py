"""Create and verify a silent review copy of a constant-rate vertical clip."""

import argparse
import json
import subprocess as sp
from fractions import Fraction
from pathlib import Path


def probe(p):
    if not p.is_file():
        raise ValueError(f"Missing file {p}")
    return json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_streams",
                "-of",
                "json",
                str(p),
            ]
        )
    )["streams"][0]


def convert(a, b, output, start, strip, repeat):
    if (
        output.suffix.lower() != ".mp4"
        or output.exists()
        or (strip and (strip.exists() or strip.suffix.lower() != ".png"))
    ):
        raise ValueError("Choose new .mp4 and .png paths")
    info = probe(a)
    fps = Fraction(info["avg_frame_rate"])
    n = int(info["nb_frames"])
    if start < 0 or (start and (not b)) or repeat < 0 or (n < 1) or (fps <= 0):
        raise ValueError("Check B offset, duration and repeat count")
    passes = repeat or (3 if n / fps < 3 else 1)
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-n", "-filter_complex_threads", "1"]
    filters = []
    for j, path in enumerate([a, b] if b else [a]):
        d = probe(path)
        if (
            d["width"] * 16 != d["height"] * 9
            or Fraction(d["r_frame_rate"]) != fps
            or Fraction(d["avg_frame_rate"]) != fps
        ):
            raise ValueError("Use 9:16 sources at the same constant frame rate")
        if int(d["nb_frames"]) < n + j * start:
            raise ValueError("B is too short at this offset")
        cmd += ["-threads", "1", "-ss", str(float(j * start / fps)), "-i", str(path)]
        f = f"[{j}:v]trim=end_frame={n},setpts=PTS-STARTPTS,scale=270:480:flags=neighbor:in_color_matrix=bt709:out_color_matrix=bt709,format=rgb24,setsar=1"
        if b:
            # Draw A/B with built-in boxes so no host fonts are required.
            letter = (
                "01110 10001 10001 11111 10001 10001 10001",
                "11110 10001 10001 11110 10001 10001 11110",
            )[j]
            f += ",drawbox=x=4:y=4:w=14:h=18:c=black:t=fill"
            for y, row in enumerate(letter.split()):
                for x, pixel in enumerate(row):
                    if pixel == "1":
                        f += f",drawbox=x={6 + 2 * x}:y={6 + 2 * y}:w=2:h=2:c=white:t=fill"
        filters.append(f + f"[v{j}]")
    f = "[v0][v1]hstack=inputs=2" if b else "[v0]null"
    if passes > 1:
        f += f",loop=loop={passes - 1}:size={n}:start=0"
    filters.append(
        f
        + f",setpts=N/({fps}*TB),scale={(2160 if b else 1080)}:1920:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709[out]"
    )
    sp.run(
        cmd
        + [
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[out]",
            "-an",
            "-map_metadata",
            "-1",
            "-map_chapters",
            "-1",
            "-c:v",
            "libx264",
            "-threads",
            "1",
            "-preset",
            "ultrafast",
            "-crf",
            "15",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-movflags",
            "+faststart",
            "-frames:v",
            str(n * passes),
            str(output),
        ],
        check=True,
    )
    v = probe(output)
    fields = "codec_name pix_fmt width height color_space color_transfer color_primaries nb_frames".split()
    values = [v.get(k) for k in fields]
    with output.open("rb") as fh:
        header = fh.read(1024 * 1024)
    if (
        values
        != [
            "h264",
            "yuv420p",
            2160 if b else 1080,
            1920,
            "bt709",
            "bt709",
            "bt709",
            str(n * passes),
        ]
        or Fraction(v["avg_frame_rate"]) != fps
        or (not 0 < header.find(b"moov") < header.find(b"mdat"))
    ):
        raise ValueError(f"Verify frame rate, faststart and format {values}")
    print(*values, fps, "fps faststart")
    if strip:
        k = min(n, 6)
        sp.run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-n",
                "-threads",
                "1",
                "-filter_threads",
                "1",
                "-i",
                str(output),
                "-vf",
                f"scale=-1:480:flags=neighbor,tile={k}x1",
                "-frames:v",
                "1",
                "-threads",
                "1",
                str(strip),
            ],
            check=True,
        )
        print("strip", k, probe(strip)["width"], "x", probe(strip)["height"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("a", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--b", type=Path)
    p.add_argument("--start-b", type=int, default=0)
    p.add_argument("--strip", type=Path)
    p.add_argument(
        "--repeat", type=int, default=0, help="Total passes, 0 for automatic"
    )
    t = p.parse_args()
    try:
        convert(t.a, t.b, t.output, t.start_b, t.strip, t.repeat)
    except (
        OSError,
        KeyError,
        IndexError,
        ValueError,
        ZeroDivisionError,
        sp.CalledProcessError,
    ) as e:
        p.error(f"Check FFmpeg and CFR frame counts. {e}")
