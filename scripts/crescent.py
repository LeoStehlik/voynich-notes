"""Follow the red crescent across Beinecke MS 408. See note 14.

For each transcription keep its native alphabet. One label is one IVTFF
record, with separators intact unless a test explicitly relaxes this rule.
No readings or pronunciations are supplied. Standard library, Python 3.9+.
"""

import re
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb, prod
from typing import NamedTuple

from containers import GC
from data408 import ZL, IT, RF, read, read_inputs, labels, zps, compatible
from sectors import EXTRA, SIGNS, fits

EDITIONS = (ZL, IT, GC, RF)
ANCHOR = ("f77v", 4)
MOON = ("f67r2", 62)
SHEETS = ((75, 84), (76, 83), (77, 82), (78, 81), (79, 80))
BODY_STARTS = [13, 16, 19, 23, 26, 29, 32, 35, 38, 41, 44, 48]
TARGET = 10  # zero based sector, with caption at record 52 + 10


class Caption(NamedTuple):
    page: str
    n: int
    category: str
    words: tuple
    illustration: str
    sheet: int

    @property
    def loc(self):
        return self.page, self.n

    @property
    def display(self):
        return self.page + "." + str(self.n) + " " + self.category

    @property
    def text(self):
        return ".".join(self.words)


def label_rows(pages, meta):
    return [
        Caption(
            p,
            n,
            k,
            w,
            meta[p].get("I", "-"),
            int(meta[p]["B"]) if meta[p].get("Q") == "M" else 0,
        )
        for p, rows in pages.items()
        for n, k, w, _ in rows
        if k.startswith("L")
    ]


def clean(word, gc):
    return bool(re.fullmatch(r"[a-zA-Z0-9]+" if gc else r"[a-z]+", word))


def singletons(labels_in, gc):
    return [r for r in labels_in if len(r.words) == 1 and clean(r.text, gc)]


def tally(hits):
    return tuple(sum(r.sheet == s for r in hits) for s in range(1, 6))


def common(a, b):
    # A record on the receiving side scores at most once.
    forms = {r.words for r in a if r.words}
    return [r for r in b if r.words in forms]


def edges(a, b):
    return [(x, y) for x in a for y in b if x.words and x.words == y.words]


def rate(x):
    return f"{x} ({float(x):.4%})"


def pool_report(b, hits):
    # Exchange individual caption slots within each stratum. All target
    # captions already match. Do not model the chance of their discovery.
    assert len({r.words for r in hits}) == len(hits)
    assert all(r.sheet == 3 for r in hits)
    m = len(hits)
    only = Fraction(comb(tally(b)[2], m), comb(len(b), m))
    anywhere = Fraction(sum(comb(n, m) for n in tally(b)), comb(len(b), m))
    print("All", m, "on 77/82 if fixed in advance", rate(only))
    print("All on any one of the five", rate(anywhere))
    candidates = [r for r in b if r.loc != ANCHOR]
    others = [r for r in hits if r.loc != ANCHOR]
    assert len(others) + 1 == m and len(candidates) + 1 == len(b)
    for title, key in [
        ("Slots", lambda r: "*"),
        ("Category", lambda r: r.category),
        ("First two", lambda r: r.text[:2]),
        ("Category and first two", lambda r: (r.category, r.text[:2])),
        ("Length", lambda r: len(r.text)),
        ("Length and first two", lambda r: (len(r.text), r.text[:2])),
    ]:
        sizes = Counter(map(key, candidates))
        aim = Counter(key(r) for r in candidates if r.sheet == 3)
        need = Counter(map(key, others))
        prob = prod(
            Fraction(comb(aim[t], v), comb(sizes[t], v)) for t, v in need.items()
        )
        print(
            "Fixed anchor",
            title,
            rate(prob),
            [(t, v, aim[t], sizes[t]) for t, v in need.items()],
        )


def shared_prefixes(hits, gc):
    words = sorted({r.text for r in singletons(hits, gc)})
    return [
        (x, y) for x, y in combinations(words, 2) if len(x) >= 3 and y.startswith(x)
    ]


def match_report(pages, meta, gc, split):
    lab = label_rows(pages, meta)
    a = [r for r in lab if r.illustration == "A"]
    s = [r for r in a if r.category == "Ls"]
    b = [r for r in lab if r.illustration == "B"]
    assert len(s) == 76 and tally(b) == (46, 8, 45, 7, 10)
    assert len({r.loc for r in lab}) == len(lab)
    for r in b:
        assert int(r.page[1:-1]) in SHEETS[r.sheet - 1]
    matches = edges(a, b)
    corpus = Counter(t for rows in pages.values() for _, _, w, _ in rows for t in w)
    assert next(t.text for t in a if t.loc == MOON) == next(
        t.text for t in b if t.loc == ANCHOR
    )
    print("Records in bathing section", len(b), tally(b))
    print(
        "Sky caption / bath caption / full form / occurrences as an unambiguous exact group"
    )
    for x, y in matches:
        assert clean(x.text, gc)
        print(x.display, y.display, y.text, corpus[y.text])
    assert corpus[next(r.text for r in b if r.loc == ANCHOR)] == 2
    print(
        "Face captions only",
        [
            (x.n, y.display, x.text)
            for x, y in matches
            if x.page == "f67r2" and x.category == "Ls"
        ],
    )
    faces = singletons([r for r in s if r.page == "f67r2"], gc)
    one = singletons(b, gc)
    print(
        "Allow one transcription-character insertion, deletion or substitution for single-group labels",
        len(faces),
        len(one),
        [(x.text, y.text) for x in faces for y in one if compatible(x.text, y.text, 1)],
    )
    sets = [
        ("Ls", s),
        ("All astronomical labels", a),
        ("Entire quire 9", [r for r in lab if meta[r.page].get("Q") == "I"]),
        ("Zodiac Lz", [r for r in lab if r.category == "Lz"]),
        ("Fragments Lf", [r for r in lab if r.category == "Lf"]),
        ("All non-bath labels", [r for r in lab if r.illustration != "B"]),
    ]
    for title, src in sets:
        hits = common(src, b)
        rare = [r.text for r in singletons(hits, gc) if corpus[r.text] == 2]
        print(
            title,
            len(src),
            "bath slots",
            len(hits),
            tally(hits),
            "two-token forms",
            rare,
            "nested",
            shared_prefixes(hits, gc),
        )
    for title, src in sets[:2]:
        print("Controls for", title)
        hits = common(src, b)
        if not split:
            pool_report(b, hits)
        cleanhits = common(singletons(src, gc), singletons(b, gc))
        print(
            "Clean single groups",
            len(singletons(src, gc)),
            len(singletons(b, gc)),
            len(cleanhits),
            tally(cleanhits),
        )
        for minimum in [1, 3]:
            groups = {
                w for r in src for w in r.words if clean(w, gc) and len(w) >= minimum
            }
            partial = [r for r in b if set(r.words) & groups]
            print(
                "Include pieces of labels, minimum",
                minimum,
                len(partial),
                tally(partial),
                sorted({w for r in partial for w in r.words if w in groups}),
            )
    more = [
        (x.display, y.display, y.text) for x, y in edges(sets[2][1], b) if x not in a
    ]
    print("Additional quire 9 edges", more)
    short = next(r.text for r in b if r.loc == ("f77r", 5))
    print(
        "Bath labels with initial short form",
        [(r.display, r.text) for r in b if r.text.startswith(short)],
    )
    print(
        "Contrasting readings",
        [
            (r.display, r.text)
            for r in lab
            if r.loc in (("f68r1", 23), ("f77r", 49), ("f82r", 37), ("f82v", 45))
        ],
    )
    return {(x.loc, y.loc) for x, y in matches}


def word_sets(lines, gc):
    """No word pairs across a record boundary, unreadable group or drawing break."""
    words, pairs = set(), set()
    for line in lines:
        words.update(t for t in line if clean(t, gc))
        pairs.update(
            (x, y) for x, y in zip(line, line[1:]) if clean(x, gc) and clean(y, gc)
        )
    return words, pairs


def ranks(vals, i):
    v = vals[i]
    return (sum(x > v for x in vals) + 1, sum(x >= v for x in vals))


def body_report(pages, meta, gc):
    bodies = [[] for _ in BODY_STARTS]
    for n, k, w, _ in pages["f67r2"]:
        if k == "Pb":
            bodies[sum(n >= start for start in BODY_STARTS) - 1].append(w)
    assert [len(x) for x in bodies] == [2, 3, 3, 3, 2, 2, 2, 2, 3, 3, 3, 4]
    body = [word_sets(lines, gc) for lines in bodies]
    q13 = [f"f{n}{side}" for n in range(75, 85) for side in "rv"]
    pages13 = {q: [w for n, k, w, _ in pages[q] if k.startswith("P")] for q in q13}
    assert all(pages13.values())
    original = [word_sets(pages13[p], gc) for p in q13]
    print("Sector 11 paragraph", [" ".join(w) for w in bodies[TARGET]])
    print(
        "Counts of query groups by page containing them",
        [(t, sum(t in vs for vs, _ in original)) for t in sorted(body[TARGET][0])],
    )
    print(
        "Complete matches by page",
        [
            (p, sorted(body[TARGET][0] & orig[0]))
            for p, orig in zip(q13, original)
            if body[TARGET][0] & orig[0]
        ],
    )
    for group, sets, index in [
        (
            "page",
            [original[i : i + 1] for i in range(len(original))],
            q13.index("f77v"),
        ),
        ("leaf", [original[i : i + 2] for i in range(0, 20, 2)], 2),
        (
            "sheet",
            [
                [sample for q, sample in zip(q13, original) if int(meta[q]["B"]) == n]
                for n in range(1, 6)
            ],
            2,
        ),
    ]:
        targets = [
            (set().union(*(s[0] for s in g)), set().union(*(s[1] for s in g)))
            for g in sets
        ]
        df = Counter(t for v, _ in targets for t in v)
        print(
            group,
            "target hits",
            sorted(body[TARGET][0] & targets[index][0]),
            "pairs",
            sorted(body[TARGET][1] & targets[index][1]),
        )
        for metric in ("words", "reciprocal_df", "pairs"):

            def score(v, t):
                if metric == "pairs":
                    return len(v[1] & t[1])
                shared = v[0] & t[0]
                if metric == "words":
                    return len(shared)
                return sum((Fraction(1, df[w]) for w in shared), Fraction())

            a = [score(body[TARGET], t) for t in targets]
            b = [score(v, targets[index]) for v in body]
            assert a[index] == b[TARGET]
            print(
                metric,
                "forward ranks",
                ranks(a, index),
                "of",
                len(a),
                "reverse ranks",
                ranks(b, TARGET),
                "of 12",
                "max",
                str(max(a)),
                str(max(b)),
            )
            if metric == "words":
                print("Forward scores", a, "reverse scores", b)
    other = {
        t
        for n, k, w, _ in pages["f77v"]
        if n in [1, 2, 3, 5]
        for t in w
        if clean(t, gc)
    }
    print("Remaining four labels over or under pipes", sorted(other))
    print(
        "Which small paragraphs contain one of their groups",
        [(j + 1, sorted(other & v)) for j, (v, _) in enumerate(body) if other & v],
    )
    print(
        "Any exact word pair of target sector anywhere on the twenty pages",
        sorted(body[TARGET][1] & set.union(*(u for _, u in original))),
    )


def zodiac_report(pages, gc):
    faces = ["".join(w) for n, k, w, _ in pages["f67r2"] if k == "Ls"]
    assert len(faces) == 12
    vals = defaultdict(set)
    for q, sign in zip(zps, labels):
        for _, k, w, _ in pages[q]:
            if k.startswith("C") or k == "Lz":
                vals[sign].update(t for t in w if clean(t, gc))
                if k == "Lz" and all(clean(t, gc) for t in w):
                    vals[sign].add("".join(w))
    # Restrict the earlier proposed alignments using only independent
    # positions of the seven extra labels. Do not optimise on the faces.
    sols = list(fits(set(EXTRA)))

    def allowed(seq):
        return any(all(seq[k] == val for k, val in sol.items()) for sol in sols)

    arrangements = [
        tuple((a + j * d) % 12 for j in range(12))
        for a, d in product(range(12), (1, -1))
    ]
    chosen = [v for v in arrangements if allowed(v)]
    assert len(chosen) == 2
    print("Sector 11 predictions", [SIGNS[v[TARGET]] for v in chosen])
    for n in (0, 4):

        def same(v, x):
            if n == 0:
                return v == x
            return len(v) >= n and len(x) >= n and v[-n:] == x[-n:]

        matches = [
            (j, s)
            for j, t in enumerate(faces)
            if clean(t, gc)
            for s in SIGNS
            if any(same(t, x) for x in vals.get(s, ()))
        ]

        def score(seq):
            return sum(SIGNS[seq[j]] == s for j, s in matches)

        print(
            "Zodiac",
            "complete" if not n else "final four transcription characters",
            "all",
            [(j + 1, faces[j], s) for j, s in matches],
        )
        print(
            "Two fixed readings",
            list(map(score, chosen)),
            "all placements, score and multiplicity",
            sorted(Counter(map(score, arrangements)).items()),
        )


def main():
    raw = read_inputs(EDITIONS)
    sets = []
    for nm in EDITIONS:
        for split in (False, True):
            print("\n", nm, "split" if split else "join")
            pages, meta = read(raw[nm], split)
            sets.append(match_report(pages, meta, nm == GC, split))
            marked = (
                re.sub(r"<@[^>]+>", "", raw[nm])
                .replace("<~>", "<->")
                .replace("<->", ".!.")
            )
            body_report(read(marked, split)[0], meta, nm == GC)
            zodiac_report(pages, nm == GC)
    print("\nExact locations stable across four files and both spacing conventions")
    for a, b in sorted(set.intersection(*sets)):
        print(a, b)


if __name__ == "__main__":
    main()
