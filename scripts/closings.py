"""The right-hand group at the end of the starred pages. Note 27.

Exploratory. The two inset lines were seen before the comparison was
designed. Conditioning on the remaining paragraph ends cannot undo that.
No reading, word sense or sound is supplied.
"""

from collections import Counter
from fractions import Fraction

from data408 import read, read_inputs, ZL, IT, compatible
from crescent import EDITIONS, GC
from echoes import gather, merge, group_by, role, addr
from roles import STARS

NOTICED = ("f105r", "f108v")
SPECIAL = ("Pr", "Pc")


def at(raw, loc, j=-1, eds=EDITIONS):
    """Align edges of the same numbered line. Internal spaces can disagree."""
    cells = [raw[e].get(loc, (None, ()))[1] for e in eds]
    if any(len(row) < (j + 1 if j >= 0 else -j) for row in cells):
        return ()
    return tuple(row[j] for row in cells)


def pages(d, whole=False):
    """End at the change of format on 116r.30 unless asked for every line."""
    result = {}
    for p in STARS:
        rr = [r for r in d[p] if whole or p != "f116r" or r[0] <= 30]
        assert all(k == "P0" or k in SPECIAL for i, k, w, n in rr)
        result[p] = [(p, i) for i, k, w, n in rr]
    return result


def ends(d, pp):
    """Past the last line or followed by an explicit new paragraph."""
    new = {(p, i) for p in pp for i, k, w, b in d[p] if b}
    return {
        p: [a for a, b in zip(r, r[1:] + [None]) if b is None or b in new]
        for p, r in pp.items()
    }


def model(pool, score):
    """One uniformly chosen paragraph ending per page, independent by page.
    Return the actual total and the exact reference distribution.
    """
    dist = {0: 1}
    actual = 0
    for records in pool.values():
        actual += score(records[-1])
        weights = Counter(map(score, records))
        new = Counter()
        for i, k in dist.items():
            for j, h in weights.items():
                new[i + j] += k * h
        dist = new
    size = sum(dist.values())
    mean = Fraction(sum(i * k for i, k in dist.items()), size)
    ge = Fraction(sum(k for i, k in dist.items() if i >= actual), size)
    return "%d vs %.3f, upper fraction %s (%.7f)" % (actual, mean, ge, ge)


def columns(pool, score):
    return [
        sum(score(r[-1]) for r in pool.values()),
        len(pool),
        sum(score(a) for r in pool.values() for a in r[:-1]),
        sum(len(r) - 1 for r in pool.values()),
    ]


def biggest(keys):
    return {k for k, n in keys.items() if n >= 4}


def display(counts, raw, pool, eds=EDITIONS):
    hi = biggest(counts)
    score = lambda a: at(raw, a, eds=eds) in hi
    print(
        len(hi),
        "forms",
        "page ends/total, other ends/total",
        *columns(pool, score),
        "hits",
        " ".join(addr(r[-1]) for r in pool.values() if score(r[-1])) or "none",
    )


def audit(source, split=False):
    raw, tabs = gather(source, split)
    d, m = read(source[ZL], split)
    marks = merge(tabs)
    counts = Counter(marks.values())
    prints = group_by(marks)
    top = biggest(counts)
    print("\nSplit uncertain spaces", split)
    print(
        "Joint captions, distinct forms, frequency spectrum",
        len(marks),
        len(counts),
        sorted(Counter(counts.values()).items()),
    )
    for v in sorted(top):
        print(
            "/".join(v), counts[v], *[addr(a) + "/" + role(a, tabs) for a in prints[v]]
        )
    pp = pages(d)
    pool = ends(d, pp)
    print("Starred section, through f116r.30, paragraph breaks from ZL")
    for e in EDITIONS:
        print("Single-file captions and boundaries", e, end=" ")
        dd, _ = read(source[e], split)
        display(
            Counter((z.text,) for z in tabs[e].values()), raw, ends(dd, pages(dd)), (e,)
        )
    print("Joint", end=" ")
    display(counts, raw, pool)
    if split:
        return
    print("Joint, using IT paragraph breaks", end=" ")
    dd, _ = read(source[IT])
    display(counts, raw, ends(dd, pages(dd)))
    print("Keep all of 116r", end=" ")
    display(counts, raw, ends(d, pages(d, True)))
    print("Omit 116r", end=" ")
    display(counts, raw, {p: r for p, r in pool.items() if p != "f116r"})
    print("No captions on 75v because grouping is debatable", end=" ")
    display(Counter(v for a, v in marks.items() if a[0] != "f75v"), raw, pool)
    print("No figure or tube captions", end=" ")
    display(
        Counter(v for a, v in marks.items() if role(a, tabs) not in ["Ln", "Lt"]),
        raw,
        pool,
    )
    print(
        "Actual endings. Numbers give positions with this label, other paragraph ends on that page with a top-five form, total other paragraph ends."
    )
    for p, r in pool.items():
        a = r[-1]
        print(
            addr(a),
            raw[ZL][a][0],
            "/".join(at(raw, a)),
            counts[at(raw, a)],
            sum(at(raw, b) in top for b in r[:-1]),
            len(r) - 1,
        )
    print("All last-group hits on a line")
    for p, r in pp.items():
        for a in r:
            if at(raw, a) in top:
                print(
                    addr(a),
                    at(raw, a)[0],
                    "page" if a == r[-1] else "paragraph" if a in pool[p] else "line",
                )
    print("Selected inset lines and their immediate successors in the surviving text")
    allq = [a for r in pages(d, True).values() for a in r]
    for i, a in enumerate(allq):
        if raw[ZL][a][0] in SPECIAL or a in (("f111r", 54), ("f116r", 30)):
            b = allq[i + 1]
            print(
                addr(a),
                raw[ZL][a][0],
                ".".join(raw[ZL][a][1]),
                "next",
                addr(b),
                raw[ZL][b][1][0],
            )
    print(
        "Joint caption frequency by position. Page / number of pages, other ends / number of other ends."
    )
    for part in ("all lines", "paragraphs"):
        unit = pp if part == "all lines" else pool
        for minimum in range(1, 5):
            print(
                part,
                ">=",
                minimum,
                *columns(unit, lambda a: counts[at(raw, a)] >= minimum),
            )
    for j in (0, -3, -2, -1):
        print(
            "Paragraph final lines, index",
            j,
            *columns(pool, lambda a: at(raw, a, j) in top),
        )
    print("ZL paragraph ends, families. Includes the four inset lines.")
    for label, check in [
        ("ok or ot", lambda w: w.startswith(("ok", "ot"))),
        ("ending y", lambda w: w.endswith("y")),
        ("ok or ot ending y", lambda w: w.startswith(("ok", "ot")) and w.endswith("y")),
        ("o", lambda w: w.startswith("o")),
    ]:
        print(label, *columns(pool, lambda a: check(at(raw, a)[0])))
    print("ZL comparison sets for the four hits (match initial two of last group)")
    for r in pool.values():
        last = at(raw, r[-1])
        if last in top:
            print(
                addr(r[-1]),
                *[at(raw, a)[0] for a in r if at(raw, a)[0][:2] == last[0][:2]],
            )
    print(
        "104r and 104v. This extra pattern was noticed while checking the 23 page endings."
    )
    for e in EDITIONS:
        dd, _ = read(source[e])
        p = ends(dd, pages(dd))
        start, mid, prefix = (
            ("8am", "1Co", "4oh") if e == GC else ("daiin", "cheeo", "qok")
        )
        print(e)
        for a in (("f104r", 45), ("f104v", 44)):
            print(addr(a), ".".join(raw[e][a][1]))

        def screen(a):
            words = raw[e][a][1]
            return len(words) >= 3 and words[0] == start and mid in "".join(words[1:3])

        def similar(a):
            w = raw[e][a][1]
            return (
                len(w) >= 3
                and w[-3].startswith(prefix)
                and min(len(z) for z in w[-2:]) >= 3
                and compatible(w[-1], w[-2], 1)
            )

        def exact(a):
            w = raw[e][a][1]
            return len(w) >= 2 and w[-1] == w[-2]

        print("  same last two groups", *columns(p, exact))
        print("  start", start, *columns(p, lambda a: raw[e][a][1][0] == start))
        total = [a for a, (k, w) in raw[e].items() if k in ("P0", "Pc", "Pr") and w]
        print("  all P0/Pc/Pr", len(total))
        for label, test in [
            ("first group plus early sequence", screen),
            ("last trio", similar),
            ("both", lambda a: screen(a) and similar(a)),
        ]:
            print("  ", label, *[addr(a) for a in total if test(a)])
    print(
        "All ordinary lines of the entire final gathering. Individual occurrences / those on f108v"
    )
    for v in sorted(top):
        fields = []
        for j, e in enumerate(EDITIONS):
            ww = [
                (p, ws.count(v[j]))
                for (p, i), (k, ws) in raw[e].items()
                if p in STARS and k == "P0"
            ]
            fields.append(
                "%d/%d" % (sum(c for p, c in ww), sum(c for p, c in ww if p == "f108v"))
            )
        print(v[0], *fields)
    print(
        "Choose one paragraph end on each page. Independent choices, uniform within page. Descriptive only."
    )
    for tag, sel in [
        ("all", pool),
        (
            "omit both noticed pages",
            {p: r for p, r in pool.items() if p not in NOTICED},
        ),
        (
            "also omit 116r",
            {p: r for p, r in pool.items() if p not in NOTICED + ("f116r",)},
        ),
        ("whole 116r", ends(d, pages(d, True))),
        (
            "only ends starting o (on pages with final o-initial)",
            {
                p: [a for a in r if at(raw, a)[0].startswith("o")]
                for p, r in pool.items()
                if at(raw, r[-1])[0].startswith("o")
            },
        ),
        (
            "only same two initial letters in ZL",
            {
                p: [a for a in r if at(raw, a)[0][:2] == at(raw, r[-1])[0][:2]]
                for p, r in pool.items()
            },
        ),
        (
            "only same length group in ZL",
            {
                p: [a for a in r if len(at(raw, a)[0]) == len(at(raw, r[-1])[0])]
                for p, r in pool.items()
            },
        ),
        (
            "only same last letter in ZL",
            {
                p: [a for a in r if at(raw, a)[0][-1:] == at(raw, r[-1])[0][-1:]]
                for p, r in pool.items()
            },
        ),
    ]:
        print(
            tag,
            "pages with alternatives",
            sum(len(r) > 1 for r in sel.values()),
            "of",
            len(sel),
        )
        print("  hit", model(sel, lambda a: int(at(raw, a) in top)))
        print("  total caption positions", model(sel, lambda a: counts[at(raw, a)]))
    print("All centred or right-aligned lines outside the final gathering")
    for p, r in d.items():
        if p in STARS:
            continue
        for i, k, w, s in r:
            if k in SPECIAL:
                a = p, i
                print(
                    addr(a),
                    k,
                    "last record" if i == r[-1][0] else "other",
                    w[-1],
                    counts[at(raw, a)],
                )
    print(
        "Elsewhere. Last P0/Pc/Pr record by panel, using last of those records even if another kind follows"
    )
    remainder = {
        p: [(p, i) for i, k, w, b in r if k in ("P0", *SPECIAL)]
        for p, r in d.items()
        if p not in STARS
    }
    other = {p: r for p, r in remainder.items() if r}
    display(counts, raw, other)


def main():
    source = read_inputs(EDITIONS)
    for split in [False, True]:
        audit(source, split)


if __name__ == "__main__":
    main()
