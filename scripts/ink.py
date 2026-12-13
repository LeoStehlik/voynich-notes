"""Optional pixel check of f69v. Use Python 3.9+, NumPy and Pillow.
No image editing. Retrieve one public Yale IIIF region, or pass its JPEG as
--image FILE. Compare polar radii of dark, brown-toned pixels to the labels
above long and short tubes. Read notebook 12 before interpreting.
"""

import argparse
import io
import hashlib
import urllib.request
from math import degrees, atan2
from pathlib import Path
import numpy as np
from PIL import Image

URL = "https://collections.library.yale.edu/iiif/2/1006199/1010,830,1800,1800/full/0/default.jpg"
SHA = "fc1fd85535c4ffb5465333bbf24fb175ae3c954a9caaf8735de97511e03298a2"
# Points identified for an earlier reading aid, on the Yale region
# 772,591,2300,2290 at width 930. Use their angles only. Do not select
# pixels by distance from these points, their transcriptions or cap positions.
POINTS = [
    [217, 392],
    [242, 330],
    [300, 290],
    [330, 218],
    [391, 222],
    [421, 193],
    [482, 229],
    [534, 201],
    [576, 243],
    [631, 258],
    [638, 337],
    [700, 359],
    [689, 417],
    [718, 475],
    [675, 508],
    [688, 562],
    [630, 582],
    [636, 652],
    [572, 665],
    [531, 715],
    [473, 695],
    [415, 711],
    [372, 657],
    [301, 666],
    [287, 605],
    [217, 556],
    [209, 509],
    [185, 466],
]


def load():
    p = argparse.ArgumentParser()
    p.add_argument("--image", type=Path)
    f = p.parse_args().image
    if f:
        jpeg = f.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=110) as src:
            jpeg = src.read()
    if hashlib.sha256(jpeg).hexdigest() != SHA:
        raise ValueError(
            "Check against the Yale image and region used in this experiment."
        )
    image = Image.open(io.BytesIO(jpeg))
    assert image.size == (1800, 1800) and image.mode == "RGB"
    return np.asarray(image, dtype=np.int16).transpose(2, 0, 1)


def compare(v):
    u, v = v[::2], v[1::2]
    return (
        round(float(np.mean(u)), 1),
        round(float(np.mean(v)), 1),
        round(float(np.mean(v - u)), 1),
        int(sum(v > u)),
        int(sum(v > np.roll(u, -1))),
    )


def trial(
    rgb,
    cx=900,
    cy=899,
    limit=139,
    rmin=430,
    rmax=800,
    phase=None,
    half=4,
    base=10,
    brown=16,
    illustrate=False,
):
    r, g, b = rgb
    i, j = np.where((g < limit) & (r - g >= base) & (g - b >= brown))
    a = np.rad2deg(np.arctan2(i - cy, j - cx))
    d = np.hypot(i - cy, j - cx)
    inc = (d >= rmin) & (d <= rmax)
    d = d[inc]
    a = a[inc]
    p = []
    if illustrate:
        print("Record / pixels / near / median / far / central 80 percent span")
    for k, (u, v) in enumerate(POINTS):
        if phase is None:
            desired = degrees(
                atan2(v * 2300 / 930 + 591 - 830 - cy, u * 2300 / 930 + 772 - 1010 - cx)
            )
        else:
            desired = phase + (360 / 28) * k
        keep = np.abs((a - desired + 180) % 360 - 180) <= half
        values = d[keep]
        q = np.quantile(values, [0.1, 0.5, 0.9])
        p.append([*q, q[2] - q[0]])
        if illustrate:
            print("%2i %4i %.1f %.1f %.1f %.1f" % (4 + k, len(values), *q, q[2] - q[0]))
    print(
        "angles",
        phase or "located",
        "width each side",
        half,
        "centre",
        cx,
        cy,
        "radius",
        rmin,
        rmax,
        "green below",
        limit,
        "red and green excess",
        base,
        brown,
    )
    for name, q in zip(("near", "median", "far", "span"), np.asarray(p).T):
        print(name, *compare(q))


if __name__ == "__main__":
    data = load()
    print(
        "Summary lines give pale mean / dark mean / difference / dark farther than previous pale and next pale."
    )
    trial(data, illustrate=True)
    for limit in [125, 132, 147]:
        trial(data, limit=limit)
    for rmin, rmax in [(440, 775), (460, 765), (450, 760), (480, 760), (490, 775)]:
        trial(data, rmin=rmin, rmax=rmax)
    for half in [3, 5]:
        trial(data, half=half)
    for cx, cy in [(870, 909), (885, 916), (915, 882)]:
        trial(data, cx, cy)
    for colour in [(8, 12), (12, 18)]:
        trial(data, base=colour[0], brown=colour[1])
    for phase in [192.86, 189.86, 191.86, 193.86, 195.86]:
        trial(data, phase=phase)
    for limit in [124, 132, 147]:
        trial(data, phase=192.86, limit=limit)
    for rmax in [750, 775, 820]:
        trial(data, phase=192.86, rmax=rmax)
    for half in [3, 5, 6.42]:
        trial(data, phase=192.86, half=half)
