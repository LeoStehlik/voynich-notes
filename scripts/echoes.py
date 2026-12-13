"""Exact caption matches across pictures in Beinecke MS 408, notes 19-21.

Only the Python standard library is needed. The joint key records spelling
in each transcription separately. Agreement means that *the same two
locations* match within each file, not just that similar words turn up.
"""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb

from crescent import EDITIONS, GC, ZL, singletons, label_rows
from data408 import read, read_inputs
from reference_book import ROW, flatten

ROLES = "Lf Ls Lz Ln Lt Lc".split()
# IVTFF illustration codes P (Lf and Lc), A, Z, B (Ln and Lt)
KIND = dict(zip(ROLES, "PAZBBP"))


def gather(source, split=False):
    tabs = {}
    raw = {}
    for edition in EDITIONS:
        d, m = read(source[edition], split)
        raw[edition] = {(p, i): (k, words) for p in d for i, k, words, _ in d[p]}
        # f99r.6 and .7 together give a two-group caption and are excluded.
        candidates = singletons(label_rows(flatten(d), m), edition == GC)
        tabs[edition] = {r.loc: r for r in candidates if r.category in ROLES}
    return raw, tabs


def merge(tabs):
    common = set.intersection(*(set(tab) for tab in tabs.values()))
    ans = {}
    for loc in sorted(common):
        assert len({tab[loc].category for tab in tabs.values()}) == 1
        ans[loc] = tuple(tab[loc].text for tab in tabs.values())
    return ans


def group_by(mapping):
    index = defaultdict(list)
    for loc, key in mapping.items():
        index[key].append(loc)
    return index


def addr(loc):
    return "%s.%s" % loc


def role(loc, tabs):
    return tabs[ZL][loc].category


def count_pairs(tabs, values):
    out = Counter()
    for pos in group_by(values).values():
        for u, v in combinations(pos, 2):
            a, b = [role(i, tabs) for i in [u, v]]
            out[tuple(sorted([a, b], key=ROLES.index))] += 1
    return out


def domains(sizes, k):
    """Exact probability k slots sampled without replacement reach >=3 kinds.
    A count over the four types, preserving the total number of slots.
    """
    total = sum(sizes)
    all_one = sum(comb(n, k) for n in sizes)
    exactly_two = sum(
        comb(x + y, k) - comb(x, k) - comb(y, k) for x, y in combinations(sizes, 2)
    )
    return 1 - Fraction(all_one + exactly_two, comb(total, k))


def condition(tabs, values, stratum, key):
    # Redistribute entire four-file tuples among eligible slots in the
    # stratum. Expectations use linearity. No independence of pairs assumed.
    roles = {loc: role(loc, tabs) for loc in values}
    blocks = defaultdict(dict)
    for loc, w in values.items():
        blocks[stratum(w)][loc] = w
    expected = Counter()
    multi = Fraction()
    for g, block in blocks.items():
        sizes = Counter(roles[x] for x in block)
        kinds = Counter(KIND[roles[x]] for x in block)
        repeats = Counter(block.values())
        for w, n in repeats.items():
            if n < 3:
                continue
            reach = domains([kinds[x] for x in "PAZB"], n)
            multi += reach
            if w == key:
                print(
                    " focal slots",
                    len(block),
                    " ".join(x + str(kinds[x]) for x in "PAZB"),
                    "k",
                    n,
                    "chance >=3 kinds conditional on k",
                    "%.4f" % float(reach),
                )
        if len(block) < 2:
            continue
        rate = Fraction(sum(comb(n, 2) for n in repeats.values()), comb(len(block), 2))
        for a, b in combinations(ROLES, 2):
            expected[a, b] += sizes[a] * sizes[b] * rate
    print(" expected number of forms reaching 3+ kinds", "%.3f" % float(multi))
    print(
        " expected Lf-Ls Lf-Lz pairs",
        *("%.3f" % float(expected["Lf", x]) for x in ["Ls", "Lz"]),
    )


def inventory(tabs, both):
    print("Eligible single-group captions", *ROLES)
    by_file = []
    for t, tab in tabs.items():
        print(t, *(sum(r.category == k for r in tab.values()) for k in ROLES))
        print(
            "  bands, category/distinct/top4 tokens",
            *(
                (k, len(c), sum(n for _, n in c.most_common(4)))
                for k in ROLES
                for c in [Counter(r.text for r in tab.values() if r.category == k)]
            ),
        )
        # Count with this file's own role codes before intersecting slots.
        by_file.append(count_pairs({ZL: tab}, {x: r.text for x, r in tab.items()}))
    print("all files at once", *(sum(role(x, tabs) == k for x in both) for k in ROLES))
    print("Pairs of locations, not types. ZL IT GC RF joint")
    by_file.append(count_pairs(tabs, both))
    for a, b in combinations(ROLES, 2):
        print(a, b, *(c[a, b] for c in by_file))
    all_terms = group_by(both)
    print(
        "Joint slots, types, histogram (multiplicity:types)",
        len(both),
        len(all_terms),
        sorted(Counter(map(len, all_terms.values())).items()),
    )
    print("Per role: slots, distinct, maximum multiplicity, largest 4 share")
    for a in ROLES:
        counts = Counter(w for loc, w in both.items() if role(loc, tabs) == a)
        n = sum(counts.values())
        print(
            a,
            n,
            len(counts),
            max(counts.values()),
            "%.3f" % (sum(v for _, v in counts.most_common(4)) / n),
        )
    print("Complete joint cross-role list. Order ZL/IT/GC/RF.")
    for w, pos in sorted(all_terms.items()):
        if len({role(p, tabs) for p in pos}) > 1:
            print("/".join(w), *(role(v, tabs) + "-" + addr(v) for v in pos))
    reach = [
        w
        for w, pos in all_terms.items()
        if len({KIND[role(p, tabs)] for p in pos}) >= 3
    ]
    print(">=3 illustrated families", len(reach), *sorted("/".join(w) for w in reach))
    for name, func in [
        ("any", lambda w: 0),
        ("ZL length", lambda w: len(w[0])),
        ("ZL length + first two", lambda w: (len(w[0]), w[0][:2])),
    ]:
        print("Shuffle within", name)
        condition(tabs, both, func, both.get(("f99v", 6)))


def row_summary(tabs, both):
    print("\nEXPLORATORY. Reusing the 40 row groups in note 05.")
    data = {}
    for p, ranges in ROW.items():
        for i, (l, r) in enumerate(ranges, 1):
            data[p, i] = [
                both[(p, n)]
                for n in range(l, r + 1)
                if (p, n) in both and role((p, n), tabs) == "Lf"
            ]
    print(
        "rows, tokens, nonempty",
        len(data),
        sum(map(len, data.values())),
        sum(bool(x) for x in data.values()),
    )
    not_in_rows = [
        addr(loc) for loc in both if loc[0] not in ROW and role(loc, tabs) == "Lf"
    ]
    print("outside map", *not_in_rows)
    for method in ("all four", "ZL only"):
        if method == "ZL only":
            data = {
                (p, i): [
                    (tabs[ZL][p, n].text,)
                    for n in range(l, r + 1)
                    if (p, n) in tabs[ZL] and role((p, n), tabs) == "Lf"
                ]
                for p, ranges in ROW.items()
                for i, (l, r) in enumerate(ranges, 1)
            }
        overlaps = Counter()
        for u, v in combinations(data, 2):
            if u[0] == v[0]:
                continue
            common = set(data[u]) & set(data[v])
            overlaps[len(common)] += 1
            if common:
                print(method, u, v, *(w[0] for w in sorted(common)))
        print(
            method,
            "cross-panel row comparisons",
            sum(overlaps.values()),
            sorted(overlaps.items()),
        )
        panels = {
            p: set(w for (pp, i), ws in data.items() if pp == p for w in ws)
            for p in ROW
        }
        double = [
            (p, q)
            for p, q in combinations(panels, 2)
            if len(panels[p] & panels[q]) >= 2
        ]
        print("Panel pairs eligible for two identical types in any allocation", double)
    # All plant panel pairs including the two with a single labelled row.
    plant = defaultdict(set)
    for loc, w in both.items():
        if role(loc, tabs) == "Lf":
            plant[loc[0]].add(w)
    eligible = [
        (p, q)
        for p, q in combinations(sorted(plant), 2)
        if len(plant[p] & plant[q]) >= 2
    ]
    print("all panels with an Lf, eligible for two types", len(plant), eligible)
    if eligible != [("f88r", "f99v")]:
        return
    p, q = eligible[0]
    shared = plant[p] & plant[q]
    same = turn = restricted = raw_turn = Fraction(1)
    for page in [p, q]:
        # Clear joint caption slots. Keep every other position where it is.
        slots = [
            (i, (page, n))
            for i, (l, r) in enumerate(ROW[page], 1)
            for n in range(l, r + 1)
        ]
        clean_slots = [(i, x) for i, x in slots if x in both and role(x, tabs) == "Lf"]
        print(
            page,
            "joint rows",
            [
                " ".join(both[x][0] for j, x in clean_slots if i == j)
                for i in range(1, len(ROW[page]) + 1)
            ],
        )
        for label, s in [
            ("joint", clean_slots),
            ("all map slots", slots),
            (
                "ot- only",
                [(i, x) for i, x in clean_slots if both[x][0].startswith("ot")],
            ),
        ]:
            group = [i for i, x in s]
            hit = [j for j, (i, x) in enumerate(s) if both.get(x) in shared]
            assert len(hit) == 2
            n = len(group)
            a = sum(comb(c, 2) for c in Counter(group).values())
            b = comb(n, 2)
            steps = sum(
                group[(hit[0] + k) % n] == group[(hit[1] + k) % n] for k in range(n)
            )
            print(
                " ",
                label,
                "row sizes",
                sorted(Counter(group).items()),
                "same row %s/%s; cyclic %s/%s" % (a, b, steps, n),
            )
            if label == "joint":
                same *= Fraction(a, b)
                turn *= Fraction(steps, n)
            elif label == "all map slots":
                raw_turn *= Fraction(steps, n)
            else:
                restricted *= Fraction(a, b)
    for name, value in [
        ("any joint position", same),
        ("rotate joint sequence", turn),
        ("rotate with missing slots", raw_turn),
        ("shuffle ot- slots", restricted),
    ]:
        print(
            "Both on one row on each panel,",
            name,
            value,
            "%.2f%%" % (100 * float(value)),
        )


def relocation(tabs, both):
    """Expected number of pairs of repeated types occupying the same two
    rows on different panels. Condition on different kinds of slot.
    Each repeated plant type occurs exactly twice in this sample.
    """
    locrow = {
        (p, n): (p, i)
        for p, ranges in ROW.items()
        for i, (l, r) in enumerate(ranges, 1)
        for n in range(l, r + 1)
        if (p, n) in both and role((p, n), tabs) == "Lf"
    }
    repeats = {
        k: v for k, v in group_by({x: both[x] for x in locrow}).items() if len(v) > 1
    }
    assert all(len(v) == 2 for v in repeats.values())
    print("Repeated forms and occupied slots in row map")
    for w, locs in sorted(repeats.items()):
        print(w[0], *(addr(loc) for loc in locs))
    print("ZL ot- five-character positions")
    for pos, row in sorted(locrow.items()):
        if both[pos][0].startswith("ot") and len(both[pos][0]) == 5:
            print(addr(pos), row[1], both[pos][0])
    for title, key in [
        ("all", lambda w: 0),
        ("length", len),
        ("opening", lambda w: w[:2]),
        ("opening and length", lambda w: (w[:2], len(w))),
        ("opening, length, end", lambda w: (w[:2], len(w), w[-1])),
    ]:
        counts = defaultdict(Counter)
        for loc, row in locrow.items():
            counts[key(both[loc][0])][row] += 1
        expected = Fraction()
        print("Stratum", title)
        for u, v in combinations(sorted(repeats), 2):
            a = counts[key(u[0])]
            b = counts[key(v[0])]
            same = a is b
            total = comb(sum(a.values()), 2) * comb(sum(b.values()) - 2 * same, 2)
            ok = sum(
                a[r] * a[s] * (b[r] - same) * (b[s] - same)
                for r, s in combinations(a, 2)
                if r[0] != s[0]
            )
            assert 0 <= ok <= total and total > 0
            expected += Fraction(ok, total)
            if (u[0], v[0]) == ("otaly", "otoky"):
                print("  focal pair only", ok, "/", total)
        print(
            "  expected pairs under relocation", str(expected), "%.6f" % float(expected)
        )

    # What is forced if all six one-group repeats are redistributed?
    print(
        "All rearrangements of two pairs among seven ot- slots. Other slots carry unique values."
    )
    for suffix in (False, True):
        slots = [
            (loc, row)
            for loc, row in sorted(locrow.items())
            if both[loc][0].startswith("ot")
            and len(both[loc][0]) == 5
            and (not suffix or both[loc][0].endswith("y"))
        ]
        choices = list(combinations(range(len(slots)), 2))
        tests = success = 0
        for a, b in choices:
            for c, e in choices:
                if {a, b} & {c, e}:
                    continue
                tests += 1
                first = {slots[a][1], slots[b][1]}
                second = {slots[c][1], slots[e][1]}
                if first == second and slots[a][1][0] != slots[b][1][0]:
                    success += 1
        print("suffix held", suffix, success, tests)


def trails(raw, tabs, both):
    print(
        "\nEXPLORATORY. Follow the complete forms into running, circular and radial text."
    )
    for loc in [("f99v", 6), ("f88r", 5), ("f100v", 7)]:
        for i, t in enumerate(EDITIONS):
            word = both[loc][i]
            hits = [
                (pos, code)
                for pos, (code, ws) in raw[t].items()
                for w in ws
                if w == word
            ]
            print(t[:2], word, len(hits), *(addr(p) + "." + k for p, k in hits))
    print("Inspect uncertain matches and membership of whole spokes")
    for x in [
        ("f70v1", 6),
        ("f72v3", 32),
        ("f73r", 1),
        ("f67r1", 8),
        ("f67r1", 9),
        ("f68v1", 7),
        ("f88r", 12),
        ("f101v", 2),
        ("f101v", 3),
    ]:
        print(addr(x), *(".".join(tab[x][1]) for tab in raw.values()))
    plant = group_by({loc: w for loc, w in both.items() if role(loc, tabs) == "Lf"})
    print(
        "Compare every Ri and Ro record with all Lf forms. Require the same index from the left."
    )
    hits = Counter()
    for pos, (code, words) in raw[ZL].items():
        if code not in ("Ri", "Ro"):
            continue
        hits["records"] += 1
        sets = [tab[pos][1] for tab in raw.values()]
        for j, key in enumerate(zip(*sets), 1):
            if key not in plant:
                continue
            mode = "whole" if all(len(x) == 1 for x in sets) else "part"
            hits[mode] += 1
            print(mode, addr(pos), j, key[0], *(addr(loc) for loc in plant[key]))
    print("Totals", sorted(hits.items()))
    print("Secondary check dropping the index constraint")
    for pos, (code, words) in raw[ZL].items():
        if code not in ("Ri", "Ro"):
            continue
        sets = [tab[pos][1] for tab in raw.values()]
        for key in sorted(plant):
            if all(w in ws for w, ws in zip(key, sets)) and key not in list(zip(*sets)):
                print("Index differs", addr(pos), key[0])


def main():
    source = read_inputs(EDITIONS)
    raw, tabs = gather(source)
    both = merge(tabs)
    inventory(tabs, both)
    row_summary(tabs, both)
    relocation(tabs, both)
    trails(raw, tabs, both)
    print("\nSplit all uncertain spaces, retain only whole single-group captions")
    _, other = gather(source, True)
    check = merge(other)
    print(
        "slots",
        len(check),
        "pairs Lf-Ls, Lf-Lz",
        *(count_pairs(other, check)["Lf", k] for k in ["Ls", "Lz"]),
    )
    for pos in [("f88r", 5), ("f88r", 6), ("f99v", 6), ("f99v", 9), ("f100v", 7)]:
        print(
            addr(pos),
            [addr(x) for x in check if pos in check and check[x] == check[pos]],
        )


if __name__ == "__main__":
    main()
