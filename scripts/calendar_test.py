"""How a manuscript table survives arbitrary renaming and rotation.
See notes/04-copy.md for the primary sources. Python 3.9+.
"""

import re
import xml.etree.ElementTree as ET
from itertools import combinations, product
from statistics import mean, median

from data408 import (
    IT,
    ZL,
    compatible,
    labels,
    plain,
    read,
    read_inputs,
    short,
    zones,
    zps,
)


def tang(xml):
    # This particular tabulation is in a commentary excluded from the separate spacing experiment.
    text = "".join(ET.fromstring(xml).find(".//{*}body").itertext())
    rows = re.findall(r"[一二三四五六七八九十]+日　([㐀-鿿]{12})", text)
    assert len(rows) == 30
    months = list(zip(*rows))
    print("Tang table T1299, 0388a22 to 0388b23. Rows, columns", len(rows), len(months))
    print("First month", "".join(months[0]))
    assert all(len(set(col)) == 28 and col[:2] == col[28:] for col in months)
    print(
        "Overlap of distinct labels between two halves",
        sorted({len(set(c[:15]) & set(c[15:])) for c in months}),
    )
    print(
        "Shared labels per month pair",
        sorted({len(set(a) & set(b)) for a, b in combinations(months, 2)}),
    )
    print("Distinct labels for days 2 and 17 in month one", months[0][1], months[0][16])
    return months


def paired(a, b, tol):
    graph = [[j for j, y in enumerate(b) if compatible(x, y, tol)] for x in a]
    held = {}

    def attempt(i, seen):
        for j in graph[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in held or attempt(held[j], seen):
                held[j] = i
                return True
        return False

    for i in range(len(a)):
        attempt(i, set())
    return [(a[i], b[j]) for j, i in sorted(held.items())]


def calendar(d, months):
    parts = {
        f: ["".join(t) for _, k, t, _ in d[f] if k == "Lz" and plain("".join(t))]
        for f in zps
    }
    print("Unordered paired halves, base and one edit in two alphabets")
    for i, j in combinations(range(1, 5), 2):
        f, g = zps[i], zps[j]
        a, b = parts[f], parts[g]
        print(
            f,
            g,
            len(a),
            len(b),
            len(paired(a, b, 0)),
            len(paired(a, b, 1)),
            len(paired(list(map(short, a)), list(map(short, b)), 1)),
            paired(a, b, 1),
        )
    groups = {
        z: [w for f, sign in zip(zps, labels) if sign == z for w in parts[f]]
        for z in zones
    }
    print(
        "Readable and distinct in each sign",
        [(z, len(v), len(set(v))) for z, v in groups.items()],
    )
    shared = []
    for s, r in combinations(zones, 2):
        a, b = groups[s], groups[r]
        same = len(paired(a, b, 0))
        shared.append((same, 60 - len(a) - len(b) + same, s, r))
    print(
        "Pairs of signs. exact min/median/max",
        min(shared),
        median(x[0] for x in shared),
        max(shared),
    )
    print(
        "maximum allowing all unknown and missing slots to help",
        max(shared, key=lambda x: x[1]),
    )
    print("Crossing sequence")
    print(
        [
            (s, r, sorted(set(groups[s]) & set(groups[r])))
            for s, r in zip(zones, zones[1:])
        ]
    )

    # Keep the actual missing or unreadable slots, compare with Chinese table.
    # Pad the one absent Gemini label at the end and vary the start arbitrarily.
    # The conservative upper bound for observed data counts each unreadable slot
    # as rescuing at most one pair. This needs no assumption about order.
    full = {
        s: [
            plain("".join(t))
            for f, sign in zip(zps, labels)
            if sign == s
            for _, k, t, _ in d[f]
            if k == "Lz"
        ]
        for s in zones
    }
    print(
        "Reading coverage out of 30 per sign",
        [(s, len(full[s]), sum(full[s])) for s in zones],
    )
    masked = {}
    for i, s in enumerate(zones):
        masked[s] = [w for ok, w in zip(full[s], months[i]) if ok]
    controls = [len(paired(masked[s], masked[t], 0)) for s, t in combinations(zones, 2)]
    print(
        "Real Chinese columns at same missing slots, first ten months, min/median/max",
        min(controls),
        median(controls),
        max(controls),
    )
    print(
        "Worst possible lower bound for any two 28-name columns",
        min(
            28 - (60 - len(groups[s]) - len(groups[t]))
            for s, t in combinations(zones, 2)
        ),
    )


def hours(d):
    """Try the reversing half-sign order in Brhat Jataka 1.11.
    Keep the transcript order as a convention only. Train on the split wheels,
    then flip the sets of 15 loci on each of the seven other 30-locus wheels.
    Gemini has 29 loci. The center Pisces caption remains in transcription order.
    """
    c = {
        f: [w if plain(w) else None for _, k, t, _ in d[f] if k == "Cc" for w in t]
        for f in zps
    }
    legends = {
        f: [
            "".join(t) if plain("".join(t)) else None
            for _, k, t, _ in d[f]
            if k == "Lz"
        ]
        for f in zps
    }
    print("slots", [len(legends[p]) for p in zps])
    for tag, pool in [("caption", legends), ("band", c)]:
        print(tag)
        sets = [set(pool[f]) - {None} for f in zps[1:5]]
        ss = [set(pool[f]) - {None} for f in zps]
        for i, j in combinations(range(4), 2):
            rest = [sets[k] for k in range(4) if k not in (i, j)]
            a, b = sets[i], sets[j]
            only = (a & b) - set.union(*rest)
            print(
                i,
                j,
                len(a & b),
                len(a | b),
                round(len(a & b) / len(a | b), 3),
                "unique",
                sorted(only),
                "other sides",
                {
                    w: [
                        lab
                        for q, lab in enumerate(labels)
                        if w in ss[q] and lab not in ("Aries", "Taurus")
                    ]
                    for w in sorted(only)
                },
            )
        print(
            "dark and pale intersections",
            sorted(sets[0] & sets[3]),
            sorted(sets[1] & sets[2]),
        )
    print("hold-out")
    days = {
        s: [w for f, z in zip(zps, labels) if s == z for w in legends[f]] for s in zones
    }

    def pair(z):
        a = days[z]
        half1 = set(a[:15]) - {None}
        half2 = set(a[15:]) - {None}
        return (half1, half2) if zones.index(z) % 2 == 1 else (half2, half1)

    solar, lunar = (set.union(*xs) for xs in zip(pair("Aries"), pair("Taurus")))
    hits = []
    for s, r in days.items():
        if s in ("Aries", "Taurus") or len(r) != 30:
            continue
        a, b = pair(s)
        good = (a & solar, b & lunar)
        bad = (a & lunar, b & solar)
        hits.append((sum(map(len, good)), sum(map(len, bad))))
        print(s, list(map(sorted, good)), list(map(sorted, bad)))
    pm = [sum(run) for run in product(*hits)]
    print(
        "Same and opposite",
        [sum(e) for e in zip(*hits)],
        "as good",
        sum(x >= pm[0] for x in pm),
        len(pm),
        "two-sided",
        sum(abs(x - mean(pm)) >= abs(pm[0] - mean(pm)) for x in pm) / len(pm),
    )


if __name__ == "__main__":
    data = read_inputs([ZL, IT, "T21n1299.xml"])
    months = tang(data["T21n1299.xml"])
    for name in (ZL, IT):
        print(name)
        d, m = read(data[name])
        calendar(d, months)
        hours(d)
