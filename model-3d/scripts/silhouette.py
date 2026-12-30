"""Compare silhouette overlap and signed deviations by grid cell."""

import argparse
import cv2
import numpy as np


def silhouette(path):
    im = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_UNCHANGED)
    if im is None:
        raise SystemExit(f"Cannot read {path}")
    if im.ndim == 3 and im.shape[2] == 4 and (im[..., 3].min() < 128):
        m = im[..., 3] > 127
    else:
        im = im[..., None] if im.ndim == 2 else im[..., :3]
        corners = np.concatenate([im[0], im[-1], im[:, 0], im[:, -1]]).astype(int)
        m = np.abs(im.astype(int) - np.median(corners, 0)).max(-1) > 24
    if not m.any():
        raise SystemExit(f"Empty silhouette: {path}")
    return m


def fit(m, height=400, side=600):
    y, x = np.nonzero(m)
    k = height / (np.ptp(y) + 1)
    M = np.float32(
        [
            [k, 0, side / 2 - k * (x.min() + x.max()) / 2],
            [0, k, side / 2 - k * (y.min() + y.max()) / 2],
        ]
    )
    return (
        cv2.warpAffine(m.astype(np.uint8), M, (side, side), flags=cv2.INTER_NEAREST) > 0
    )


def compare(r, m, n=12):
    iou = (r & m).sum() / (r | m).sum()
    dist = lambda a: cv2.distanceTransform((~a).astype(np.uint8), cv2.DIST_L2, 5)
    height = np.ptp(np.nonzero(r)[0]) + 1
    d = np.where(m & ~r, dist(r), np.where(r & ~m, -dist(m), 0)) / height * 100
    f = [
        [
            "." if not (b := (c := t)[np.abs(c) > 0.5]).size else f"{b.mean():+.1f}"
            for t in np.array_split(z, n, 1)
        ]
        for z in np.array_split(d, n, 0)
    ]
    return (iou, np.abs(d).max(), f)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("reference")
    a.add_argument("model")
    a.add_argument("--output")
    a.add_argument("--grid", type=int, default=12)
    a.add_argument("--no-fit", action="store_true")
    o = a.parse_args()
    r, m = (silhouette(o.reference), silhouette(o.model))
    if o.no_fit and r.shape != m.shape:
        raise SystemExit("Equal dimensions required with --no-fit")
    if not o.no_fit:
        r, m = (fit(r), fit(m))
    iou, worst, f = compare(r, m, o.grid)
    print(f"overlap {iou:.3f}   maximum deviation {worst:.1f} % of height")
    print("\n".join((" ".join((f"{c:>6}" for c in z)) for z in f)))
    if o.output:
        im = np.full((*r.shape, 3), 255, np.uint8)
        im[r & m] = 190
        im[m & ~r] = (60, 60, 230)
        im[r & ~m] = (230, 120, 40)
        cv2.imencode(".png", im)[1].tofile(o.output)
