"""Measure the position of colour on two historical diagrams, without editing.
See note 15. Use Python 3.9+, NumPy and Pillow. No network by default.
"""

import argparse
import hashlib
import io
import math
from itertools import combinations, product
from pathlib import Path
import urllib.request

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
# Distances in pixels on the exact image identified below. Face centres
# marked visually on a 1530-wide copy, then scaled to native coordinates.
YALE = (
    "ms408-67r2.jpg",
    "https://collections.library.yale.edu/iiif/2/1006194/2380,125,2540,2580/full/0/default.jpg",
    "31a060a9229cd8faff9dc2bf271eee4d87fff6b432b86c104deb4de758c6fb00",
)
WALTERS = (
    "walters-w73-4r.jpg",
    "https://art.thewalters.org/images/art/CPS_W.73.4R_Fp_DD.jpg",
    "d9d1d91e7f95139b9fbebc7c9b58af23d1195849310179dc0cff4d6b11f3e015",
)
Y_POINTS = [
    (475, 732),
    (575, 575),
    (728, 504),
    (889, 518),
    (1030, 629),
    (1090, 771),
    (1078, 929),
    (941, 1091),
    (797, 1139),
    (654, 1117),
    (510, 999),
    (462, 864),
]
W_POINTS = [
    (610, 470),
    (466, 381),
    (331, 439),
    (286, 555),
    (324, 665),
    (454, 727),
    (604, 651),
]
# Each measurement is within one small region. The outside boundary is used
# only for estimating local background. No sampling of the central star.
DY, DX = np.mgrid[-100:101, -100:101]
DIST = np.hypot(DX, DY)


def load(info, where, fetch):
    name, url, sha = info
    if fetch:
        with urllib.request.urlopen(url, timeout=240) as f:
            data = f.read()
    else:
        data = (where / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError("Check file version for " + name)
    pic = Image.open(io.BytesIO(data))
    assert pic.mode == "RGB"
    return np.asarray(pic, dtype=np.int16)


def measure(rgb, cx, cy, radius, origin):
    """Angle clockwise from top. Positive tangential displacement = local left."""
    r, g, b = rgb[cy - 100 : cy + 101, cx - 100 : cx + 101].transpose(2, 0, 1)
    angle = math.atan2(cx - origin[0], origin[1] - cy)
    # The tangent pointing toward the preceding sector, not toward the page left.
    # Compute the numerator in integer arithmetic. Pixels exactly on the
    # radial divider are then neutral on all platforms, even at rational slopes.
    east, north = cx - origin[0], origin[1] - cy
    side = (-DX * north - DY * east) / math.hypot(north, east)
    region = (DIST > radius * 48 / 35) & (DIST <= radius * 65 / 35)
    mask = DIST < radius
    rb = r - b
    adj = rb - np.median(rb[region])

    def delta(m, coord):
        return adj[m & (coord > 0)].mean() - adj[m & (coord < 0)].mean()

    weight = np.maximum(adj, 0) * mask
    centroid = (weight * side).sum() / weight.sum()
    return [
        angle,
        adj[mask].mean(),
        delta(mask, side),
        centroid,
        (r - g)[mask].mean(),
        delta(mask, DX),
        delta(region, side),
    ]


def cycle(matrix, colors=None):
    """Fit one angular cycle. Leave each disk out once, including in the baseline."""
    a, z = matrix[:, :2].T
    base = np.ones((len(a), 1))
    if colors is not None:
        base = np.column_stack([base, colors])
    model = np.column_stack([base, np.sin(a), np.cos(a)])

    def predict(x, omit=None):
        keep = np.arange(len(a)) != omit if omit is not None else np.ones(len(a), bool)
        co = np.linalg.lstsq(x[keep], z[keep], rcond=None)[0]
        return x @ co, co

    def loss(x):
        fit, co = predict(x)
        full = np.sum((z - fit) ** 2)
        cv = sum((z[i] - predict(x, i)[0][i]) ** 2 for i in range(len(a)))
        return full, cv, co

    b0, b1, _ = loss(base)
    f0, f1, coef = loss(model)
    peak = math.degrees(math.atan2(coef[-2], coef[-1])) % 360
    return 1 - f0 / b0, f1 / b1, peak


def describe(matrix):
    r2, rel, peak = cycle(matrix)
    return f"R2 {r2:.4f} held-out squared error ratio {rel:.3f} fitted maximum {peak:.1f} degrees"


def study(name, rgb, points, r, center):
    def run(radius, dx=0, dy=0):
        return np.array(
            [measure(rgb, x + dx, y + dy, radius, center) for x, y in points]
        )

    m = run(r)
    print(name, len(points), "discs. Positive differences favour the named side.")
    print(
        "position / x / y / degrees clockwise from top / extra R-B / local left minus right /",
        "centroid to local left / mean R-G / page right minus left / outer left minus right",
    )
    for j, ((x, y), row) in enumerate(zip(points, m), 1):
        a, *z = row
        print(j, x, y, f"{math.degrees(a) % 360:.1f}", *(f"{v:.2f}" for v in z))
    print("Primary", describe(m))
    print(
        "Positive local-left contrast, centroid, page-right contrast, outside left contrast",
        [int(sum(m[:, i] > 0)) for i in (2, 3, 5, 6)],
    )
    for radius in (r - 6, r, r + 6):
        matrices = [run(radius, x, y) for x, y in product((-4, 0, 4), repeat=2)]
        contrast = np.concatenate(matrices)
        ratios = np.array([cycle(v) for v in matrices])
        print("Radius", radius, describe(matrices[4]))
        print(
            "All nine offsets",
            len(contrast),
            "disc samples",
            "positive local contrast",
            int(sum(contrast[:, 2] > 0)),
            "positive centroid",
            int(sum(contrast[:, 3] > 0)),
            "positive page right",
            int(sum(contrast[:, 5] > 0)),
            "lowest local contrast",
            f"{min(contrast[:, 2]):.2f}",
        )
        print(
            "Range of R2, relative error",
            [(round(float(min(v)), 4), round(float(max(v)), 4)) for v in ratios.T[:2]],
        )
        if len(points) == 12:
            print(
                "Yale centroid exceptions (dx, dy, sector)",
                [
                    (dx, dy, i + 1)
                    for (dx, dy), trial in zip(product((-4, 0, 4), repeat=2), matrices)
                    for i, row in enumerate(trial)
                    if row[3] <= 0
                ],
            )
    return m


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--plates", type=Path, default=ROOT / "notes" / "plates")
    source.add_argument(
        "--fetch",
        action="store_true",
        help="download both plates instead of using local JPEGs",
    )
    args = parser.parse_args()
    yale, walters = [load(info, args.plates, args.fetch) for info in (YALE, WALTERS)]
    assert yale.shape == (2580, 2540, 3) and walters.shape == (1800, 1017, 3)
    ypts = [(round(x * 2540 / 1530), round(y * 2540 / 1530)) for x, y in Y_POINTS]
    v = study("Yale MS 408, f67r2", yale, ypts, 35, (1287, 1361))
    w = study("Walters W.73, f4r", walters, W_POINTS, 40, (459, 554))
    colours = np.array([int(t == "R") for t in "RYRYRYYRRYRY"])
    print(
        "Yale R-G ranges, visual red then yellow",
        [
            (round(float(min(t)), 2), round(float(max(t)), 2))
            for t in (v[colours == 1, 4], v[colours == 0, 4])
        ],
    )
    print(
        "After fitting separate mean levels for each colour, incremental R2 and CV error ratio",
        *(f"{t:.4f}" for t in cycle(v, colours)[:2]),
    )
    matched = np.array(
        [cycle(v[list(indices)])[:2] for indices in combinations(range(12), 7)]
    )
    print(
        "All", len(matched), "seven-disc subsets of Yale, retaining their true angles"
    )
    print(
        "Number with R2 at least as high as Walters",
        int(sum(matched[:, 0] >= cycle(w)[0])),
    )
    print(
        "Number with relative error at most as low as Walters",
        int(sum(matched[:, 1] <= cycle(w)[1])),
    )
    print(
        "Yale subset R2 min/median/max",
        *(f"{f(matched[:, 0]):.4f}" for f in (min, np.median, max)),
    )
    print(
        "Yale subset relative error min/median/max",
        *(f"{f(matched[:, 1]):.4f}" for f in (min, np.median, max)),
    )
    print(
        "Subsets overlap. Different works, scans and colours. No calibrated probabilities."
    )


if __name__ == "__main__":
    main()
