"""Three searches for a reference system in Yale, MS 408. See note 05.
Python 3.9+. Run with no arguments, or --data PATH for downloaded inputs.
"""

import math
from collections import Counter, defaultdict
from itertools import combinations
from statistics import mean, median

from data408 import IT, RF, ZL, compatible, plain, read, read_inputs, short

# Inclusive Lf record ranges, drawn from the IVTFF sequence and the
# illustrated rows in the q15 and q19 descriptions on voynich.nu.
ROW = {
    "f88r": [(2, 6), (13, 17), (24, 25)],
    "f88v": [(2, 5), (12, 14), (28, 30)],
    "f89r1": [(2, 5), (12, 14), (25, 27)],
    "f89r2": [(2, 5), (10, 11), (17, 21), (31, 34)],
    "f89v2": [(2, 6), (12, 14), (24, 28)],
    "f89v1": [(2, 4), (22, 24)],
    "f99r": [(2, 11), (12, 14), (20, 27), (33, 40), (46, 46)],
    "f99v": [(2, 9), (15, 20), (26, 31), (44, 44)],
    "f100r": [(1, 5), (6, 11), (16, 21)],
    "f100v": [(1, 4), (5, 9), (10, 13)],
    "f101v": [(1, 9), (10, 18)],
    "f102v2": [(3, 9), (10, 16), (25, 29)],
    "f102v1": [(2, 6), (16, 18)],
}


def flatten(d):
    # Fragment 72 has a single caption broken into two records.
    p = {n: t for n, k, t, b in d["f99r"] if k == "Lf"}
    fresh = defaultdict(list, d)
    fresh["f99r"] = [
        (n, k, p[6] + p[7] if n == 6 else t, b) for n, k, t, b in d["f99r"] if n != 7
    ]
    return fresh


def within(groups, show=False):
    """Exact mean for a shuffle within each panel, plus a separate test
    for arbitrary cyclic shifts of the label sequence against fixed row breaks."""
    observed = 0
    expected = 0
    positions = pairs = 0
    distribution = Counter({0: 1})
    for f, rows in groups.items():
        w = [label for row in rows for label in row]
        r = [k for k, row in enumerate(rows) for _ in row]
        n = len(r)
        edges = [
            (i, j)
            for i, j in combinations(range(n), 2)
            if len(w[i]) >= 4 and w[i][-4:] == w[j][-4:]
        ]
        same = sum(math.comb(len(row), 2) for row in rows)
        pairs += same
        positions += n
        expected += same * len(edges) / math.comb(n, 2)
        observed += sum(r[i] == r[j] for i, j in edges)
        if show:
            for i, j in edges:
                if r[i] == r[j]:
                    print(" ", f, r[i] + 1, w[i], w[j])
        dist = Counter(
            sum(r[(i + q) % n] == r[(j + q) % n] for i, j in edges) for q in range(n)
        )
        new = Counter()
        for a, p in distribution.items():
            for b, q in dist.items():
                new[a + b] += p * q
        distribution = new
    total = sum(distribution.values())
    print(
        "panels / rows / labels / pairs / matched / shuffle mean",
        len(groups),
        sum(map(len, groups.values())),
        positions,
        pairs,
        observed,
        round(expected, 4),
    )
    print(
        "rotation mean / fraction >= observed",
        round(sum(k * v for k, v in distribution.items()) / total, 6),
        sum(v for k, v in distribution.items() if k >= observed) / total,
    )


def endings(pages, meta):
    rows = {}
    for f, ranges in ROW.items():
        u = {
            n: "".join(t)
            for n, k, t, b in pages[f]
            if k == "Lf" and plain("".join(t)) and len("".join(t)) >= 3
        }
        for lo, hi in ranges:
            vals = [w for n, w in u.items() if lo <= n <= hi]
            if vals:
                rows[f, lo] = vals

    def same(a, b, size=4):
        return len(a) >= size and a[-size:] == b[-size:]

    def count(v, unique=False, each=False, compress=False):
        if compress:
            v = list(map(short, v))
        edges = [
            (a, b)
            for a, b in combinations(v, 2)
            if same(a, b) and (not unique or a != b)
        ]
        return int(bool(edges)) if each else len(edges)

    bypanel = defaultdict(list)
    for (f, n), words in rows.items():
        bypanel[f].append(words)
    within(bypanel, True)
    print("Leave f99v and f100v out")
    within({f: items for f, items in bypanel.items() if f not in ("f99v", "f100v")})
    hist = Counter(map(len, rows.values()))
    print("sizes", hist)
    for sec in ["P", "H", "S"]:
        data = [
            tuple(w for w in t if plain(w) and len(w) >= 3)
            for f, records in pages.items()
            if meta[f].get("I") == sec
            and (
                (meta[f].get("L") == "A" and meta[f].get("H") == "1")
                if sec != "S"
                else meta[f].get("Q") == "T"
            )
            for _, k, t, _ in records
            if k.startswith("P")
        ]
        print("Running text comparison", sec, len(data), "lines")
        # Draw independently from all windows inside lines, with replacement.
        # This differs from shuffling labels on their own panels.
        for variant in [{}, {"unique": True}, {"each": True}, {"compress": True}]:
            actual = sum(count(row, **variant) for row in rows.values())
            dist = Counter({0: 1.0})
            for size, n in sorted(hist.items()):
                v = Counter(
                    count(row[i : i + size], **variant)
                    for row in data
                    for i in range(len(row) - size + 1)
                )
                den = sum(v.values())
                assert den > 0
                for _ in range(n):
                    more = Counter()
                    for a, p in dist.items():
                        for b, num in v.items():
                            more[a + b] += p * num / den
                    dist = more
            print(
                variant,
                actual,
                "expected",
                round(sum(k * v for k, v in dist.items()), 3),
                "fraction >=",
                round(sum(v for k, v in dist.items() if k >= actual), 5),
            )


def starts(d, m):
    labs = defaultdict(list)
    for f, records in d.items():
        for n, k, t, b in records:
            if (
                k in ("Lf", "Lz", "Ln", "Lt")
                and len(t) == 1
                and len(t[0]) >= 3
                and plain(t[0])
            ):
                labs[t[0]].append((f, n))
    print("Distinct complete single-token labels of length >=3", len(labs))
    # Contrast the last star section with other paragraphs and non-opening lines.
    sub = Counter()
    for qr in [True, False]:
        for first in [True, False]:
            xs = [
                (f, n, t[0])
                for f, records in d.items()
                if (m[f]["Q"] == "T" and m[f]["I"] == "S") == qr
                for n, k, t, b in records
                if k.startswith("P") and t and b == first and plain(t[0])
            ]
            print(
                "Q20",
                qr,
                "paragraph",
                first,
                "n",
                len(xs),
                "intact",
                sum(w in labs for f, n, w in xs),
            )
            a = [(f, n, w) for f, n, w in xs if w[0] in "ptkf"]
            b = [(f, n, w) for f, n, w in a if w[1:] in labs]
            print(
                "ptkf",
                len(a),
                len(b),
                "p",
                sum(w[0] == "p" for f, n, w in a),
                sum(w[0] == "p" for f, n, w in b),
                "unique tails",
                len({w[1:] for f, n, w in b}),
                "len>=6",
                [(f, n, w) for f, n, w in b if len(w) >= 7][:10],
            )
            if first:
                print("firsts", Counter(w for f, n, w in b).most_common(40))
            if qr and first:
                sub = Counter(w[1:] for f, n, w in a)

    # Does association exceed random rare strings with the same initial, length, and frequency outside the last quire?
    space = Counter(
        w
        for f, records in d.items()
        if m[f]["Q"] != "T"
        for _, k, t, _ in records
        for w in t
        if plain(w) and len(w) >= 3
    )
    for width in [1, 2]:
        pools = defaultdict(list)
        for w, c in space.items():
            pools[w[:width], len(w), c].append(w)
        exp = obs = 0
        free = 0
        adj = Counter({0: 1.0})
        for key, pool in pools.items():
            n = len(pool)
            k = sum(x in labs for x in pool)
            if not k:
                continue
            free += k if n > k else 0
            exp += sum(sub[w] for w in pool) * k / n
            obs += sum(sub[w] for w in pool if w in labs)
            # Exact randomization distribution sampling k label forms within each pool.
            scores = [sub[w] for w in pool if sub[w]]
            if not scores:
                continue
            nonzero = Counter({(0, 0): 1})
            for v in scores:
                nonzero.update({(a + 1, s + v): p for (a, s), p in nonzero.items()})
            local = Counter()
            for (used, s), count in nonzero.items():
                r = k - used
                if 0 <= r <= n - len(scores):
                    local[s] += count * math.comb(n - len(scores), r) / math.comb(n, k)
            new = Counter()
            for a, p in adj.items():
                for b, q in local.items():
                    new[a + b] += p * q
            adj = new
        # Keep the original left-to-right additions on all Python versions.
        # The floating point algorithm of sum() changed in Python 3.12.
        tail = 0.0
        for outcome, mass in adj.items():
            if outcome >= obs:
                tail += mass
        print(
            width,
            "obs",
            obs,
            "expected",
            exp,
            "movable",
            free,
            "as good",
            tail,
        )
    return labs


# (fragment number, small picture panel, whole-plant page, stronger category).
# Zandbergen's tentative correspondences, q15 and q19. Several are correlated.
TARGETS = [
    (11, "f88r", "f90r2", False),
    (22, "f88v", "f94v", False),
    (25, "f89r1", "f57r", False),
    (28, "f89r1", "f30r", False),
    (31, "f89r1", "f33r", False),
    (35, "f89r2", "f35v", False),
    (50, "f89v2", "f10v", False),
    (54, "f89v2", "f48v", True),
    (56, "f89v2", "f24r", False),
    (61, "f89v2", "f48r", True),
    (80, "f99r", "f51r", False),
    (94, "f99r", "f96v", False),
    (95, "f99v", "f44r", False),
    (110, "f99v", "f34v", False),
    (116, "f100r", "f96v", False),
    (133, "f100v", "f13v", False),
    (136, "f100v", "f90v2", False),
    (150, "f101r", "f30v", False),
    (155, "f101r", "f49r", False),
    (168, "f101r", "f4v", False),
    (188, "f101v", "f37r", False),
    (203, "f102r1", "f37v", True),
    (204, "f102r1", "f1v", True),
    (205, "f102r2", "f47v", True),
    (206, "f102r2", "f32v", True),
    (209, "f102r2", "f53r", False),
    (212, "f102r2", "f18v", True),
    (213, "f102r2", "f23r", True),
    (225, "f102v2", "f36r", False),
    (240, "f102v1", "f19r", True),
]
links = {54: 6, 61: 28, 212: 21, 213: 22, 240: 17}


def comparisons(d, m, targets):
    pool = {
        f: {w for _, k, t, _ in li if k[0] == "P" for w in t if plain(w)}
        for f, li in d.items()
        if m[f]["I"] in ("H", "P")
    }
    docs = [f for f in pool if m[f]["I"] == "H" and pool[f]]
    print("herbal docs", len(docs))

    def match(f):
        return [g for g in docs if all(m[f].get(x) == m[g].get(x) for x in ("L", "H"))]

    idfs = {
        w: (1 + math.log((1 + len(docs)) / (1 + n))) ** 2
        for w, n in Counter(w for f in docs for w in pool[f]).items()
    }
    sizes = {f: math.sqrt(sum(idfs.get(w, 1) for w in sorted(pool[f]))) for f in pool}

    def scores(f, g):
        a = pool[f]
        b = pool[g]
        intersection = a & b
        return (
            len(intersection) / len(a | b),
            sum(idfs[w] for w in sorted(intersection)) / (sizes[f] * sizes[g]),
        )

    results = []
    for num, f, g, strong in targets:
        if num in links:
            n0 = links[num]
            tag = next("".join(t) for n, k, t, _ in d[f] if k == "Lf" and n == n0)
            check = [v for v in docs if tag in pool[v]]
            print(
                num,
                "look for",
                tag,
                g,
                "found",
                tag in pool[g],
                check[:10],
                "near",
                [w for w in sorted(pool[g]) if compatible(tag, w, 1)],
            )
        if g not in docs or not pool[f]:
            print("omit", num, f, g)
            continue
        # Compare with all caption-free running vocabularies of H panels in the same hand and Currier class as target.
        values = [scores(f, p) for p in match(g)]
        target = scores(f, g)
        if len(values) < 2:
            print("small", num, f, g)
            continue
        ranks = [
            (sum(x[i] > a for x in values) + 0.5 * sum(x[i] == a for x in values))
            / len(values)
            for i, a in enumerate(target)
        ]
        results.append((strong, num, f, g, *ranks))
        print(num, f, g, strong, len(values), [round(x, 3) for x in ranks])
    for group in [True, False, None]:
        sub = [r for r in results if group is None or r[0] == group]
        print(
            "strong",
            group,
            len(sub),
            "mean percentile of rank from top",
            [
                (
                    round(mean(row[i] for row in sub), 3),
                    round(median(row[i] for row in sub), 3),
                )
                for i in (4, 5)
            ],
        )


if __name__ == "__main__":
    data = read_inputs([ZL, IT, RF])
    for name in (ZL, IT, RF):
        d, m = read(data[name])
        print(name)
        print("Three potentially related inscriptions")
        for f, n in [("f57v", 8), ("f77v", 3), ("f108v", 20)]:
            print(f, n, next(t[0] for no, k, t, b in d[f] if n == no))
        # RF has no comparable explicit paragraph boundaries.
        if name == RF:
            continue
        d = flatten(d)
        print("---- Row effects")
        endings(d, m)
        print("---- Quire 20")
        starts(d, m)
        print("---- Picture pairs")
        comparisons(d, m, TARGETS)
