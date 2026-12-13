"""One inscription per spoke, f69v. Position, length, shared spelling.
See notebook 12 for motivation and limits. Requires Python 3.9 or newer.
"""

import csv
import functools
from collections import Counter
from itertools import combinations, product
from math import hypot
from pathlib import Path
from statistics import mean

from data408 import read_inputs, read, short, ZL, IT, RF
from containers import GC
from sounds import alternatives

RECORDS = range(4, 32)


def circle_labels(raw):
    pp, _ = read(raw)
    labels = [(n, "".join(t)) for n, k, t, _ in pp["f69v"] if k == "Ri"]
    assert [n for n, _ in labels] == list(RECORDS)
    return list(product(*(alternatives(a) for n, a in labels)))


def compare(x):
    p, b = x[::2], x[1::2]
    return (
        round(mean(p), 2),
        round(mean(b), 2),
        round(mean(b) - mean(p), 2),
        sum(u > v for u, v in zip(b, p)),
        sum(u > v for u, v in zip(b, p[1:] + p[:1])),
    )


def coordinates(cx, cy):
    fn = Path(__file__).resolve().parents[1] / "results" / "f69v-points.csv"
    with fn.open() as fp:
        d = list(csv.reader(fp))[1:]
    assert [(int(n), b) for n, b, *_ in d] == [
        (i, "pale" if i % 2 == 0 else "dark") for i in RECORDS
    ]

    def measure(x, y, i, j, k, yend):
        c, o, t = [hypot(a - cx, b - cy) for a, b in [(x, y), (i, j), (k, yend)]]
        return c, o, t, (o + t) / 2, o - t, t - c

    vals = [measure(*map(int, r)) for _, _, *r in d]
    print(
        "hand estimates centre",
        cx,
        cy,
        "pale mean / dark mean / difference / dark farther from centre than previous and following pale",
    )
    for f, v in zip(
        (
            "cap centre",
            "outer end",
            "inner end",
            "midpoint",
            "radial span",
            "inner end minus cap centre",
        ),
        zip(*vals),
    ):
        print(f, *compare(v))


def prefix(a, b):
    for i, (left, right) in enumerate(zip(a, b)):
        if left != right:
            return i
    return min(len(a), len(b))


def pairings(off):
    # Each dark item is matched with one of its two pale neighbours.
    return [(2 * i + 1, (2 * i + off) % 28) for i in range(14)]


@functools.lru_cache(None)
def sign_test(diff):
    counts = Counter({0: 1})
    for v in diff:
        new = Counter()
        for k, m in counts.items():
            new[k + v] += m
            new[k - v] += m
        counts = new
    assert sum(counts.values()) == 16384
    return sum(v for k, v in counts.items() if abs(k) >= abs(sum(diff)))


def lengths(items):
    x = tuple(map(len, items))
    tails = [sign_test(tuple(x[a] - x[b] for a, b in pairings(off))) for off in [0, 2]]
    return sum(x[::2]), sum(x[1::2]), *tails


@functools.lru_cache(None)
def exchange(scores, off):
    # The within-colour total counts each pair once. Flip each neighbouring pair.
    # After removing constants it is a quadratic polynomial in fourteen signs.
    m = dict(zip(combinations(range(28), 2), scores))

    def v(i, j):
        return m[min(i, j), max(i, j)]

    pairs = pairings(off)
    terms = []
    for i, j in combinations(range(14), 2):
        a, b = pairs[i]
        c, d = pairs[j]
        coeff = v(a, c) + v(b, d) - v(a, d) - v(b, c)
        if coeff:
            terms.append(((1 << i) | (1 << j), coeff))
    return sum(
        sum(c for t, c in terms if k & t not in (0, t)) <= 0 for k in range(16384)
    )


def affinity(items, kind):
    edges = list(combinations(range(28), 2))
    match = {
        "exact": lambda a, b: int(a == b),
        "prefix": prefix,
        "suffix": lambda a, b: prefix(a[::-1], b[::-1]),
    }[kind]
    scores = tuple(match(items[i], items[j]) for i, j in edges)
    within = sum(s for (i, j), s in zip(edges, scores) if (i - j) % 2 == 0)
    return within, sum(scores) - within, exchange(scores, 0), exchange(scores, 2)


def spacing(a, b):
    return min(abs(a - b), 28 - abs(a - b))


@functools.lru_cache(None)
def coincidences(triple):
    # Fix one member of a repeated pair at 0. The second group has two or three members.
    # Include ANY repeated distance as well as a post hoc four-step check.
    hist = Counter()
    for b in range(1, 28):
        for other in combinations(
            [p for p in range(1, 28) if p != b], 3 if triple else 2
        ):
            distances = [spacing(0, b)] + [
                spacing(x, y) for x, y in combinations(other, 2)
            ]
            other_pair = spacing(0, b) in distances[1:]
            hist["all"] += 1
            hist["same gap across different labels"] += other_pair
            hist["any repeated gap"] += len(set(distances)) < len(distances)
            hist["four across different labels"] += other_pair and spacing(0, b) == 4
    return dict(hist)


def investigate(name, raw):
    words = circle_labels(raw)
    assert all(len(s) == 28 for s in words)
    print(name, len(words), "version(s)")
    for n, w in zip(RECORDS, zip(*words)):
        print(n, ("pale" if n % 2 == 0 else "dark"), "/".join(sorted(set(w))))
    print(
        "lengths: pale and dark totals, two-sided tails out of 16384, dark with preceding / following pale"
    )
    for code, forms in [("letters", words)] + (
        [("grouped", [tuple(map(short, w)) for w in words])] if name != GC else []
    ):
        print(code, sorted(set(lengths(w) for w in forms)))
    print(
        "matching: within (182 pairs), across (196), tails >=within for each pairing out of 16384"
    )
    for method in ["exact", "prefix", "suffix"]:
        print(method, sorted(set(affinity(w, method) for w in words)))
    repeats = set()
    for w in words:
        repeats.add(
            tuple(
                (a + 4, b + 4, w[a], spacing(a, b))
                for a, b in combinations(range(28), 2)
                if w[a] == w[b]
            )
        )
    assert len(repeats) == 1
    lines = repeats.pop()
    print("group repeats and circular separations", lines)
    mult = sorted(k for k in Counter(words[0]).values() if k > 1)
    assert mult in [[2, 2], [2, 3]], mult
    print(coincidences(mult == [2, 3]))


if __name__ == "__main__":
    coordinates(790, 809)
    coordinates(760, 819)
    for name, s in read_inputs([ZL, IT, RF, GC]).items():
        investigate(name, s)
