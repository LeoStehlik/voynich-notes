"""Can three short labels on one panel reconstruct a fourth, longer one?
See note 16. Exploratory, selected after inspecting the labels.
The matching algorithm receives no word or panel to look for.
"""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from math import comb, prod
import re

from containers import GC
from crescent import EDITIONS, clean, label_rows, singletons, rate
from data408 import read_inputs, read, short


def constructions(words):
    """Enumerate all ordered triples of non-empty, distinct strings with
    AB, AC and BC present as three distinct complete labels. All cuts.
    """
    starts = defaultdict(set)
    for word in set(words):
        for i in range(1, len(word)):
            starts[word[:i]].add(word[i:])
    return sorted(
        (a, b, c)
        for a in starts
        for b in starts[a]
        for c in starts[a] & starts.get(b, set())
        if len({a, b, c}) == 3 and len({a + b, a + c, b + c}) == 3
    )


def fixed(words):
    """An independent check of the 2+2+2 case using only complete forms."""
    f = set(w for w in words if len(w) == 4)
    return sorted(
        (u[:2], u[2:], v[2:])
        for u, v in permutations(f, 2)
        if u[:2] == v[:2] and len({u[:2], u[2:], v[2:]}) == 3 and u[2:] + v[2:] in f
    )


def sweep(by_panel):
    out = []
    for p in sorted(by_panel):
        all_cuts = constructions(by_panel[p])
        equal = [t for t in all_cuts if tuple(map(len, t)) == (2, 2, 2)]
        assert fixed(by_panel[p]) == equal
        out.extend((p, t) for t in all_cuts)
    return out


def pool(rows, key, mapping=lambda s: s):
    d = defaultdict(list)
    for row in rows:
        d[key(row)].append(mapping(row.text))
    return d


def destinations(labels, tokens, allcuts):
    for p, (x, y, z) in allcuts:
        word = x + y + z
        print(
            p,
            (x, y, z),
            (x + y, x + z, y + z),
            "=>",
            word,
            "token count",
            tokens[word],
            "label positions",
            labels.get(word, []),
        )


def control_halves(words, answer):
    # Position permutations, including repeated endings as distinct slots.
    # This is conditional on the inventory of half-strings in this panel.
    print("Four-character input", words)
    counts = Counter()
    for right in permutations(w[2:] for w in words):
        probe = [u[:2] + v for u, v in zip(words, right)]
        hits = fixed(probe)
        target = any("".join(h) == answer for h in hits)
        counts["trials"] += 1
        counts["any"] += bool(hits)
        counts["target"] += target
        if len(set(probe)) == len(probe):
            counts["distinct"] += 1
            counts["distinct target"] += target
    print("End assignments", dict(counts))


def placement(rows, ab, ac, bc):
    """Exact chance all three observed forms would share a panel, any panel,
    after shuffling a given set of four-character labels among its own slots.
    AC and BC each occur once. AB can occur several times. Condition on
    the target strings and their multiplicities, not a discovery p-value.
    """
    words = Counter(r.text for r in rows)
    sizes = Counter(r.page for r in rows)
    n, m = len(rows), words[ab]
    assert words[ac] == words[bc] == 1 and m >= 1 and {len(r.text) for r in rows} == {4}
    p = sum(
        Fraction(comb(k, 2), comb(n, 2))
        * (1 - Fraction(comb(n - k, m), comb(n - 2, m)))
        for k in sizes.values()
        if k >= 3
    )
    print(
        "n",
        n,
        "counts",
        [words[w] for w in (ab, ac, bc)],
        "panel sizes >=3",
        sorted(k for k in sizes.values() if k >= 3),
        rate(p),
    )


def subwords(text):
    return [text[:4], text[:2] + text[4:], text[2:]]


def locations(book):
    where = defaultdict(list)
    for r in book:
        where[r.text].append(r.loc)
    return where


def expected_by_panel(four, locs, tokens, target):
    """Shuffle four-character records between label slots. Within a panel
    inclusion-exclusion gives the chance each of a particular triple occurs.
    Sum over panels and *all possible triples*, not just the observed one.
    """
    for title, key in [
        ("all", lambda r: "*"),
        ("role", lambda r: r.category),
        ("initial half", lambda r: r.text[:2]),
        ("role and initial half", lambda r: (r.category, r.text[:2])),
    ]:
        bins = Counter(key(r) for r in four)
        pan = defaultdict(Counter)
        counts = defaultdict(Counter)
        for r in four:
            pan[r.page][key(r)] += 1
            counts[r.text][key(r)] += 1
        accum = [Fraction() for _ in range(4)]
        candidates = fixed(counts.keys())
        for a, b, c in candidates:
            labels = [a + b, a + c, b + c]
            out = a + b + c
            exp = Fraction()
            for slots in pan.values():
                if sum(slots.values()) < 3:
                    continue
                pr = Fraction()
                for n in range(4):
                    for omitted in combinations(labels, n):
                        pr += (-1) ** n * prod(
                            Fraction(
                                comb(bins[k] - sum(counts[w][k] for w in omitted), m),
                                comb(bins[k], m),
                            )
                            for k, m in slots.items()
                        )
                assert 0 <= pr <= 1
                exp += pr
            accum[0] += exp
            if out in locs:
                accum[1] += exp
                if (
                    tokens[out] == 2
                    and len(locs[out]) == 2
                    and locs[out][0][0] != locs[out][1][0]
                ):
                    accum[2] += exp
            if out == target:
                accum[3] += exp
        print(
            "Shuffle within",
            title,
            "pooled triples",
            len(candidates),
            "expected panel-triple counts: any / attested label / rare pair / target",
            *(f"{float(value):.5f}" for value in accum),
        )


def windows(d, gc, answer):
    # 29 consecutive P groups on a page. An uncertain group occupies its
    # position. There is no wrap to the next page. All scores can overlap.
    visited = Counter()
    for p, rows in d.items():
        words = [t for _, k, ws, _ in rows if k.startswith("P") for t in ws if t != "!"]
        for i in range(len(words) - 28):
            visited["total"] += 1
            four = [w for w in words[i : i + 29] if clean(w, gc) and len(w) == 4]
            if len(set(four)) < 3:
                continue
            visited["eligible"] += 1
            out = fixed(four)
            visited["any"] += bool(out)
            visited["target"] += any("".join(t) == answer for t in out)
            if len(four) == len(set(four)) == 4:
                visited["four unique"] += 1
                visited["any among four unique"] += bool(out)
                visited["target among four unique"] += any(
                    "".join(t) == answer for t in out
                )
    print("Overlapping runs of 29 paragraph groups", sorted(visited.items()))


def census(nm, raw, split):
    print("\n", nm, "split" if split else "join")
    gc = nm == GC
    d, h = read(raw, split)
    all_rows = label_rows(d, h)
    singles = singletons(all_rows, gc)
    locs = locations(singles)
    tokens = Counter(
        t for rows in d.values() for _, _, ws, _ in rows for t in ws if clean(t, gc)
    )
    panels = pool(singles, lambda r: r.page)
    triples = sweep(panels)
    fixed_results = [(p, t) for p, t in triples if all(len(x) == 2 for x in t)]
    n4 = [len({w for w in ws if len(w) == 4}) for ws in panels.values()]
    print(
        "All labels / eligible / distinct types / panels / panels with >=3 different four-character labels",
        len(all_rows),
        len(singles),
        len(locs),
        len(panels),
        sum(n >= 3 for n in n4),
    )
    print("Panel census, all cuts", len(triples), "of which 2+2+2", len(fixed_results))
    destinations(locs, tokens, triples)
    pairlocs = sorted(
        [
            tuple(sorted(places))
            for w, places in locs.items()
            if len(places) == 2 and places[0][0] != places[1][0] and tokens[w] == 2
        ]
    )
    print(
        "All types occurring exactly twice, both clean labels on different panels",
        [
            (w, places)
            for w, places in sorted(locs.items())
            if len(places) == 2 and places[0][0] != places[1][0] and tokens[w] == 2
        ],
    )

    def page_key(r):
        return r.page

    def sheet(r):
        return h[r.page]["Q"] + h[r.page]["B"]

    # Count once for each pair of sheets, even if a type occurs repeatedly.
    sh = {k: set(v) for k, v in pool(singles, sheet).items()}
    common = []
    for a, b in combinations(sorted(sh), 2):
        for u, v in combinations(sorted(sh[a] & sh[b]), 2):
            if len(u) >= 3 and v.startswith(u):
                common.append((a, b, u, v, tokens[v]))
    print("Nested shared forms, shorter length >=3, longer frequency", common)
    if not split:
        print("Scope / all cuts / fixed / fixed with a matching full label anywhere")
        for label, group in [
            ("sheet", pool(singles, sheet)),
            ("illustration", pool(singles, lambda r: r.illustration)),
            ("all labels together", {"book": list(locs)}),
            (
                "unbroken components",
                {
                    q: [
                        t
                        for n, k, ws, _ in rows
                        if k.startswith("L")
                        for t in ws
                        if clean(t, gc)
                    ]
                    for q, rows in d.items()
                },
            ),
            (
                "join all groups per label",
                {
                    q: [
                        "".join(ws)
                        for n, k, ws, _ in rows
                        if k.startswith("L") and all(clean(t, gc) for t in ws)
                    ]
                    for q, rows in d.items()
                },
            ),
            (
                "paragraphs by panel",
                {
                    q: [
                        t
                        for n, k, ws, _ in rows
                        if k.startswith("P")
                        for t in ws
                        if clean(t, gc)
                    ]
                    for q, rows in d.items()
                },
            ),
        ]:
            arr = sweep(group)
            equal = [(p, t) for p, t in arr if all(len(x) == 2 for x in t)]
            attested = [(p, "".join(t)) for p, t in equal if "".join(t) in locs]
            print(label, len(arr), len(equal), len(attested), attested[:20])
        if not gc:
            # Collapse common multi-character EVA sequences before splitting.
            grouped = pool(singles, page_key, short)
            print(
                "Fixed after grouping common EVA sequences",
                [(p, t) for p, t in sweep(grouped) if all(len(x) == 2 for x in t)],
            )
    # Only now inspect the particular case that motivated the search.
    star = "f68r1"
    grid = [r for r in singles if r.page == star and r.category == "Ls"]
    answer = next(r.text for r in singles if r.loc == ("f67r2", 62))
    assert len(answer) == 6
    c = (answer[:2], answer[2:4], answer[4:])
    a, b, e = c
    parts = subwords(answer)
    assert (star, c) in fixed_results
    print("Reconstruction from the panel alone", fixed(r.text for r in grid))
    print(
        "Pair / panel record / whole-book tokens / standalone labels",
        [(w, [r.n for r in grid if r.text == w], tokens[w], locs[w]) for w in parts],
    )
    print(
        "Other orderings",
        [(s, tokens[s]) for s in ("".join(v) for v in permutations(c))],
    )
    print("Deleting one of three two-character groups, all o?o?o? label types")
    for x in sorted(t for t in locs if re.fullmatch("o.o.o.", t)):
        short_forms = subwords(x)
        print(
            x,
            locs[x],
            [(w, tokens[w], len(locs.get(w, []))) for w in short_forms],
            "panels with all three",
            sorted(p for p, ws in panels.items() if set(short_forms) <= set(ws)),
        )
    # Remove spaces *within* records, but retain explicit drawing interruptions
    # and keep unreadable characters opaque. No expansion of doubtful glyphs.
    inside = [
        (p, n) for p, rows in d.items() for n, k, ws, _ in rows if answer in "".join(ws)
    ]
    print("Target after removing spaces within records", inside)
    if not split:
        four = [r for r in singles if len(r.text) == 4]
        stars = [r for r in four if r.category == "Ls" and r.illustration == "A"]
        expected_by_panel(four, locs, tokens, answer)
        windows(d, gc, answer)
        print("Placement among all four-character labels")
        placement(four, *parts)
        print("Placement among four-character labels fitting o?o?")
        placement([r for r in four if re.fullmatch("o.o.", r.text)], *parts)
        print("Placement among four-character sky Ls only")
        placement(stars, *parts)
        print("All four-character labels in sky Ls", [(r.loc, r.text) for r in stars])
        control_halves([r.text for r in grid if len(r.text) == 4], answer)
        if gc:
            print("Same four records as in the EVA files")
            control_halves([r.text for r in grid if r.n in [19, 20, 25, 26]], answer)
        fourth = next(r.text for r in grid if r.n == 19)
        assert fourth[:2] == a
        f = fourth[2:]
        print(
            "Missing combinations with fourth ending, both directions",
            [(x, tokens[x]) for x in [b + f, e + f, f + b, f + e]],
        )
    return (
        set(pairlocs),
        {r.loc: r.text for r in singles},
        set((p, n) for p, n in inside),
    )


def main():
    raw = read_inputs(EDITIONS)
    runs = []
    for name in EDITIONS:
        # Keep a hard boundary through drawings. Ignore inline metadata.
        normalized = (
            re.sub(r"<@[^>]+>", "", raw[name])
            .replace("<~>", "<->")
            .replace("<->", ".!.")
        )
        for split in (False, True):
            runs.append(census(name, normalized, split))
    print("\nFour files, both spacing conventions")
    eligible = set.intersection(*(set(d) for _, d, _ in runs))
    print("Positions with one clean group every time", len(eligible))
    print(
        "Common rare label pairs by position",
        sorted(set.intersection(*(t for t, _, _ in runs))),
    )
    print(
        "Target after dropping spaces, union of positions",
        sorted(set.union(*(t for _, _, t in runs))),
    )
    for j, (_, d, _) in enumerate(runs):
        group = defaultdict(list)
        for loc in sorted(eligible):
            group[loc[0]].append(d[loc])
        eq = [(p, t) for p, t in sweep(group) if all(len(x) == 2 for x in t)]
        print(
            EDITIONS[j // 2], "split" if j % 2 else "join", "common-position fixed", eq
        )


if __name__ == "__main__":
    main()
