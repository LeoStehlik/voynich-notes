"""Look for the crescent's opening on both photographs and on the zodiac.
See note 17. All tests are exploratory. Use Python 3.9+.
"""

from collections import Counter, defaultdict
from itertools import product, groupby, combinations
from math import comb, factorial
from fractions import Fraction

from containers import GC
from crescent import BODY_STARTS, ranks, EDITIONS, TARGET, MOON, clean, label_rows
from data408 import read_inputs, read, zps, labels, short
from sectors import EXTRA, SIGNS, fits

ORDERS = [
    tuple(SIGNS[(start + i * d) % 12] for i in range(12))
    for start, d in product(range(12), (1, -1))
]
TRIALS = [
    s
    for s in ORDERS
    if any(all(s[i] == SIGNS[v] for i, v in m.items()) for m in fits(set(EXTRA)))
]
assert [s[TARGET] for s in TRIALS] == ["Scorpio", "Aries"]
SIGN = dict(zip(zps, labels))


def prefix(r, gc, n, style="first"):
    if not r.words:
        return ""
    t = r.words[0] if style != "join" else "".join(r.words)
    if style == "single" and (len(r.words) != 1 or not clean(t, gc)):
        return ""
    if style == "group" and not gc:
        t = short(t)
        gc = True  # grouped EVA introduces capitals
    return t[:n] if len(t) >= n and clean(t[:n], gc) else ""


def group_labels(lab, key):
    d = defaultdict(lambda: defaultdict(list))
    for r in lab:
        a = key(r)
        if a:
            d[r.page][a].append(r.n)
    return d


def links(d, a, b):
    # All cross-panel pairs with two or more labels on BOTH sides.
    return sorted(
        (x, y, w)
        for x in a
        for y in b
        for w in set(d[x]) & set(d[y])
        if min(len(d[x][w]), len(d[y][w])) >= 2
    )


def orientation(faces, stars, key, detailed):
    # Score the first four transcription characters or sensitivity variants.
    # No partial credit for lost signs. Same signs missing for every order.
    costs = defaultdict(Counter)
    for r in stars:
        if key(r):
            costs[key(r)][SIGN[r.page]] += 1
    matrix = [costs[key(q)] for q in faces]
    if detailed:
        print("Each face / group / hits by sign")
        for i, row in enumerate(matrix):
            print(i + 1, key(faces[i]), sorted(row.items()))
    print("Crescent in all signs", sorted(matrix[TARGET].items()))

    def hits(s, omit):
        return [
            (i + 1, sign, matrix[i][sign])
            for i, sign in enumerate(s)
            if (not omit or i != TARGET) and matrix[i][sign]
        ]

    for omit in (False, True):
        vals = [hits(s, omit) for s in ORDERS]
        print(
            "Omit crescent",
            omit,
            "two fixed trials",
            [hits(s, omit) for s in TRIALS],
            "all 24 by matching sectors",
            sorted(Counter(map(len, vals)).items()),
            "by matched labels",
            sorted(Counter(sum(x[2] for x in v) for v in vals).items()),
        )
    return {(i + 1, s) for i, m in enumerate(matrix) for s in m}


def runs(d, keyloc):
    # Contiguous blocks of Lz records in the transcription. No hand-assigned ring order.
    groups = []
    for p in zps:
        for j, (k, g) in enumerate(groupby(d[p], key=lambda rec: rec[1])):
            if k != "Lz":
                continue
            rows = [n for n, _, _, _ in g]
            hits = Counter(keyloc.get((p, n), "") for n in rows)
            hits.pop("", None)
            groups.append(
                (
                    p,
                    rows[0],
                    len(rows),
                    [(s, n) for s, n in sorted(hits.items()) if n >= 3],
                )
            )
    print(
        "Contiguous Lz blocks",
        len(groups),
        "with >=3 equal openings",
        [g for g in groups if g[3]],
    )
    print("Five-label blocks", [g for g in groups if g[2] == 5])


def local_test(stars, moon, gc):
    # The same five positions in every file. Conditional comparisons within
    # one 15-label panel protect against the frequent local ot- opening.
    region = [r for r in stars if r.page == "f71r"]
    assert len(region) == 15
    inner = [r for r in region if 13 <= r.n <= 17]
    assert len(inner) == 5
    print("Light Aries inner", [(r.n, r.text) for r in inner])
    for take in (0, 2, 3):
        slots = [
            r
            for r in region
            if not take or prefix(r, gc, take) == prefix(moon, gc, take)
        ]
        observed = {r for r in slots if prefix(r, gc, 4) == prefix(moon, gc, 4)}
        available = set(slots) & set(inner)
        assert len(observed) == 3 and observed <= available
        print(
            "Aries within panel, preserve first",
            take,
            "total and inner slots",
            len(slots),
            len(available),
            "all three inside if redistributed",
            Fraction(comb(len(available), 3), comb(len(slots), 3)),
        )
    # Any prefix, after redistributing labels just on this panel. Draw a
    # five-item set and check whether any opening reaches three or more.
    many = 0
    for sample in combinations(region, 5):
        counts = Counter(prefix(r, gc, 4) for r in sample)
        counts.pop("", None)
        many += max(counts.values(), default=0) >= 3
    print("Any four-character opening >=3 in five of these 15", many, comb(15, 5))


def assignments(length, order, ignored, floor):
    # Reassign only those signs whose sectors were retained. Thus the
    # unavailable positions do not move, and a held-out sign cannot return
    # somewhere else. Count every permutation exactly by subset recursion.
    rows = [
        (i, x) for i, x in enumerate(order) if i not in ignored and x in SIGN.values()
    ]
    n = len(rows)

    def score(i, x):
        return max(0, length[i, x] - floor)

    actual = sum(score(i, x) for i, x in rows)
    dp = {0: Counter({0: 1})}
    for i, _ in rows:
        nxt = defaultdict(Counter)
        for mask, c in dp.items():
            for j, (_, x) in enumerate(rows):
                if mask & (1 << j):
                    continue
                add = score(i, x)
                v = nxt[mask | (1 << j)]
                for total, weight in c.items():
                    v[total + add] += weight
        dp = nxt
    distr = dp[(1 << n) - 1]
    den = sum(distr.values())
    assert den == factorial(n) and actual in distr
    ge = sum(num for result, num in distr.items() if result >= actual)
    return (actual, ge, den, f"{100 * ge / den:.2f}%")


def check_rivals(length):
    print(
        "Fixed missing positions. Trial, omit, skip first n shared characters, observed score / assignments >= observed / total / share"
    )
    for s in TRIALS:
        for excluded in [(), (TARGET,), (TARGET, TARGET + 1)]:
            for floor in (0, 2):
                print(
                    s[TARGET],
                    tuple(i + 1 for i in excluded),
                    floor,
                    assignments(length, s, excluded, floor),
                )
    print(
        "No borrowing across signs. A face votes only for its strongest match, minimum three"
    )
    for i in range(12):
        best = max(length[i, x] for x in set(SIGN.values()))
        if best < 3:
            continue
        print(
            i + 1,
            best,
            sorted(x for x in set(SIGN.values()) if length[i, x] == best),
            "expected in trials",
            [s[i] for s in TRIALS],
        )


def lengths(faces, stars, gc, split):
    # Best prefix across *all* zodiac labels for each face. Unreadable
    # characters and firm spaces end the prefix. Keep signs separate.
    width = max(len(r.words[0]) for r in faces)
    length = {}
    for i, r in enumerate(faces):
        for s in stars:
            j = 0
            for n in range(1, width + 1):
                a = prefix(r, gc, n)
                if not a or a != prefix(s, gc, n):
                    break
                j = n
            k = SIGN[s.page]
            length[i, k] = max(j, length.get((i, k), 0))
            if j >= 5:
                print("At least five", i + 1, r.text, s.loc, s.text, j)
    # Equal weight per sign. The ten available signs each occur once.
    # Excluding the target sector leaves nine or ten observations. Report
    # a sum over nine after restricting to placements that have data for it.
    for omit in (False, True):
        seqs = [s for s in ORDERS if not omit or s[TARGET] in SIGN.values()]

        def total(s):
            return sum(
                length[i, x]
                for i, x in enumerate(s)
                if (not omit or i != TARGET) and x in SIGN.values()
            )

        print(
            "Sum best prefix lengths, omit crescent",
            omit,
            "fixed trials",
            [total(s) for s in TRIALS],
            "scores and counts",
            sorted(Counter(map(total, seqs)).items()),
        )
    if not split:
        check_rivals(length)
        print("Corresponding prefix lengths in both trials, dash for unavailable signs")
        for s in TRIALS:
            print([length.get(k, "-") for k in enumerate(s)])


def bands(d, gc):
    # A separate layer, no labels. Exact groups only. Compare small
    # paragraphs in the 12 compartments with circular writing in each sign.
    bodies = [set() for _ in BODY_STARTS]
    for n, k, ws, _ in d["f67r2"]:
        if k == "Pb":
            i = sum(n >= j for j in BODY_STARTS) - 1
            bodies[i].update(w for w in ws if clean(w, gc))
    circles = defaultdict(set)
    for p, s in SIGN.items():
        for _, k, ws, _ in d[p]:
            if k.startswith("C"):
                circles[s].update(w for w in ws if clean(w, gc))
    assert len(circles) == 10 and all(circles.values()) and all(bodies)
    frequency = Counter(w for words in circles.values() for w in words)
    print(
        "Nonlabel check. Distinct clean groups per body and sign",
        list(map(len, bodies)),
        [(s, len(v)) for s, v in circles.items()],
    )
    print(
        "Crescent paragraph against circles",
        [
            (s, sorted(bodies[TARGET] & v))
            for s, v in circles.items()
            if bodies[TARGET] & v
        ],
    )

    def matches(order):
        return [
            (i + 1, s, sorted(bodies[i] & circles[s]))
            for i, s in enumerate(order)
            if s in circles and bodies[i] & circles[s]
        ]

    for s in TRIALS:
        print("Trial", s[TARGET], "body to band", matches(s))
    for weighted in [False, True]:

        def score(order):
            return sum(
                (
                    Fraction(1, frequency[w] if weighted else 1)
                    for _, _, words in matches(order)
                    for w in words
                ),
                Fraction(),
            )

        values = [score(s) for s in ORDERS]
        print(
            "Body to band weighted",
            weighted,
            "trial scores and first, last ranks of 24",
            [(str(score(s)), ranks(values, ORDERS.index(s))) for s in TRIALS],
            "top",
            str(max(values)),
        )


def main():
    data = read_inputs(EDITIONS)
    print("Earlier trial placements in sector order", TRIALS)
    stable, all_edges, zodiac, all_pairs, longer = [], [], [], [], []
    for name in EDITIONS:
        gc = name == GC
        for split in (False, True):
            d, h = read(data[name], split)
            lab = label_rows(d, h)
            index = {r.loc: r for r in lab}
            moon = index[MOON]
            a = sorted({r.page for r in lab if r.illustration == "B"})
            b = sorted({r.page for r in lab if r.illustration == "P"})
            faces = [r for r in lab if r.page == "f67r2" and r.category == "Ls"]
            stars = [r for r in lab if r.category == "Lz"]
            assert len(stars) == 299 and len(faces) == 12
            print("\n", name, "split" if split else "join")
            print("Bath panels, pharmaceutical panels with labels", len(a), len(b))
            print(
                "Both photographs",
                [
                    (r.loc, r.text)
                    for r in lab
                    if r.page in ("f77v", "f99v")
                    and prefix(r, gc, 4) == prefix(moon, gc, 4)
                ],
            )
            at_five = [r for r in lab if prefix(r, gc, 5) == prefix(moon, gc, 5)]
            print(
                "All L* beginning like the first five",
                [(r.loc, r.text) for r in at_five],
            )
            longer.append({r.loc for r in at_five})
            print(
                "Whole book groups beginning like first five",
                sum(
                    1
                    for rows in d.values()
                    for _, _, ws, _ in rows
                    for w in ws
                    if clean(w, gc) and w.startswith(prefix(moon, gc, 5))
                ),
            )
            print(
                "Next caption and Pisces",
                index[("f67r2", 63)].text,
                index[("f70v2", 12)].text,
            )
            local_test(stars, moon, gc)
            lengths(faces, stars, gc, split)
            bands(d, gc)
            for style, n in [
                ("first", 4),
                ("first", 3),
                ("first", 5),
                ("join", 4),
                ("single", 4),
                ("group", 4),
            ]:
                ordinary = (style, n) == ("first", 4)
                if split and not ordinary:
                    continue
                if gc and style == "group":
                    continue

                def key(r):
                    return prefix(r, gc, n, style)

                target = key(moon)
                assert target
                bypage = group_labels(lab, key)
                twice = [
                    (p, mp[target])
                    for p, mp in sorted(bypage.items())
                    if len(mp.get(target, [])) >= 2
                ]
                trails = links(bypage, a, b)
                fig = [(r.loc, r.text) for r in stars if key(r) == target]
                print(
                    "Rule",
                    style,
                    n,
                    target,
                    "photo pair",
                    sorted(w for x, y, w in trails if (x, y) == ("f77v", "f99v")),
                    "any repeated prefix on both sides, number of bath/pharma panel pairs",
                    len({(x, y) for x, y, _ in trails}),
                )
                if ordinary:
                    print("All double matches across bath and pharma", trails)
                    print(
                        "Locations of target",
                        [(r.loc, r.text) for r in lab if key(r) == target],
                    )
                    print("Target twice or more", twice)
                    print("Zodiac labels with this prefix", fig)
                    if not split:
                        runs(d, {r.loc: key(r) for r in stars})
                    stable.append({r.loc for r in lab if key(r) == target})
                    all_edges.append({(x, y) for x, y, w in trails})
                    all_pairs.append(
                        {
                            ((x, i), (y, j))
                            for x, y, w in trails
                            for i in bypage[x][w]
                            for j in bypage[y][w]
                        }
                    )
                if style == "single":
                    continue
                align = orientation(faces, stars, key, ordinary and not split)
                if ordinary:
                    zodiac.append(align)
    print("\nAcross four readings and two treatments of doubtful spaces")
    print("Union of positions with five-initial match", sorted(set.union(*longer)))
    print(
        "Intersection of positions with five-initial match",
        sorted(set.intersection(*longer)),
    )
    same = sorted(set.intersection(*stable))
    print("Same locations with target opening", same)
    print(
        "Repeated on the same panel using stable locations",
        sorted((p, num) for p, num in Counter(p for p, n in same).items() if num >= 2),
    )
    print(
        "All stable bath/pharma double panel matches, any opening",
        sorted(set.intersection(*all_edges)),
    )
    print(
        "Same individual position matches in repeated groups",
        sorted(set.intersection(*all_pairs)),
    )
    print("Stable sector and sign matches", sorted(set.intersection(*zodiac)))
    for s in TRIALS:
        print(
            "Of these, in trial for",
            s[TARGET],
            [(i, t) for i, t in sorted(set.intersection(*zodiac)) if s[i - 1] == t],
        )


if __name__ == "__main__":
    main()
