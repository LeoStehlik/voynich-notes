"""Three tests of phonetic writing. See notes 03 and 04 for history and scope.
Run with no arguments, or --data PATH for downloaded inputs. Python 3.9+.
"""

import functools
import itertools
import random
import re
import string
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from itertools import combinations

from data408 import (
    INPUTS,
    IT,
    RF,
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


def get_corpus(rows, xml):
    body = ET.fromstring(xml).find(".//{*}body")
    cut = {"note", "mulu", "rdg", "figDesc"}
    for e in body.iter():
        if e.tag.split("}")[-1] in cut:
            tail = e.tail
            e.clear()
            e.tail = tail
    s = "".join("".join(body.itertext()).split())
    text = re.findall("[\u3400-\u9fff]+", s)
    m = {}
    for r in rows:
        for c in r["字頭"] + r["備選異體"]:
            if "\u3400" <= c <= "\u9fff":
                m.setdefault(c, r["八思巴字"])
    print(
        "dictionary",
        len(rows),
        len(set(r["八思巴字"] for r in rows)),
        len({(r["八思巴字"], r["聲調"]) for r in rows}),
    )
    print(
        "source",
        len("".join(text)),
        len(set("".join(text))),
        "mapped",
        sum(c in m for c in "".join(text)),
        len(set("".join(text)) & m.keys()),
    )

    chunks = [
        list(g)
        for line in text
        for k, g in itertools.groupby(line, key=lambda c: c in m)
        if k
    ]
    return [[m[c] for c in chunk] for chunk in chunks]


def partition(chunks, n):
    return [tuple(line[i : i + n]) for line in chunks for i in range(0, len(line), n)]


def score(words):
    freq = Counter(words)
    return [
        len(words),
        len(freq),
        sum(x >= 2 for x in freq.values()),
        round(sum(n == 1 for n in freq.values()) / len(freq), 3),
    ]


def vmass(datasets, split):
    a, b = [read(datasets[n], split)[0] for n in (ZL, IT)]

    def byline(d):
        return {(f, n, k): t for f in d for n, k, t, _ in d[f]}

    ud, vd = map(byline, [a, b])

    def one(d, line):
        return Counter(w for w in d[line] if plain(w))

    matched = Counter()
    same = Counter()
    whole = Counter()
    panels = defaultdict(set)
    for line in sorted(ud.keys() & vd.keys()):
        common = one(ud, line) & one(vd, line)
        matched.update(common)
        for w in common:
            panels[w].add(line[0])
        if ud[line] == vd[line]:
            same.update(common)
            if all(map(plain, ud[line])):
                whole.update(common)
    for n, g in [
        ("by record", matched),
        ("identical", same),
        ("clean identical", whole),
    ]:
        w = list(g.elements())
        print(split, n, score(w))
    print("by folio", sum(len(p) >= 2 for p in panels.values()))
    return matched


def alternatives(t):
    x = re.search(r"\[([a-z]+):([a-z]+)\]", t)
    return [t[: x.start()] + y + t[x.end() :] for y in x.groups()] if x else [t]


def station_tests(w):
    variants = [alternatives(v) for v in w]

    def dist(a, b):
        return min(abs(a - b), 28 - abs(a - b))

    print("counts", len(w), Counter(s[0] for s in w))
    print(
        "repeats",
        [
            (i + 4, j + 4, w[i], dist(i, j))
            for i, j in combinations(range(28), 2)
            if w[i] == w[j]
        ],
    )

    def can(i, j, tol):
        return any(compatible(a, b, tol) for a in variants[i] for b in variants[j])

    for tol in (0, 1):
        regs = [
            ((x + 13 * y) % 28, (x + 18 * y) % 28, (x + 11 * y) % 28, (x + 16 * y) % 28)
            for x in range(28)
            for y in [1, -1]
        ]
        print(
            "allow",
            tol,
            "changes. 14:19, both pairs",
            *(
                sum(
                    can(i, j, tol) and (not both or can(k, fourth, tol))
                    for i, j, k, fourth in regs
                )
                for both in [False, True]
            ),
        )
        print(
            "5-step hits",
            [
                (i + 4, w[i], w[(i + 5) % 28])
                for i in range(28)
                if can(i, (i + 5) % 28, tol)
            ],
        )


def distances(w):
    def share(a, b):
        if not a or not b:
            return 0
        return sum(1 for _ in itertools.takewhile(lambda e: e[0] == e[1], zip(a, b)))

    return [[share(a, b) for a in w] for b in w]


def score_sides(w, trials=10000, seed=1419):
    """Sum the prefixes of the two trios and the suffixes of three Sanskrit pairs.
    The Persian test sums the common prefixes of four and two adjacent names.
    Each shuffled arrangement is given the same 56 possible placements.
    Only whole, unambiguous records can score in these two affinity tests.
    """
    m = distances(w)
    r = distances([a[::-1] for a in w])
    rng = random.Random(seed)
    # 0 = Krttika, triples 8 17 23 (normal), 8 17 26 (Chandra list); Persian positions follow Muiniyya ch. ii.3.
    defs = [
        [
            (
                q,
                (q + j) % 28,
                (q + 9 * j) % 28,
                (q + 10 * j) % 28,
                (q + h * j) % 28,
                (q + (h + 1) * j) % 28,
            )
            for q in range(28)
            for j in [1, -1]
        ]
        for h in [15, 18]
    ]
    ap = [tuple((q + j * k) % 28 for k in range(6)) for q in range(28) for j in [1, -1]]

    def score(p, show=False):
        best = []
        for pos in defs:
            high = -1
            best6 = None
            for i, j, k, fourth, s, t in pos:
                a, b, c, d, e, f = p[i], p[j], p[k], p[fourth], p[s], p[t]
                score = (
                    min(m[a][c], m[c][e])
                    + min(m[b][d], m[d][f])
                    + r[a][b]
                    + r[c][d]
                    + r[e][f]
                )
                if score > high:
                    high = score
                    best6 = (a, b, c, d, e, f)
            best.append(high)
            if show:
                print("sk", high, [w[u] for u in best6])
        high = -1
        best6 = None
        for i, j, k, fourth, s, t in ap:
            a, b, c, d, e, f = p[i], p[j], p[k], p[fourth], p[s], p[t]
            score = min(m[a][b], m[b][c], m[c][d]) + m[e][f]
            if score > high:
                high = score
                best6 = (a, b, c, d, e, f)
        if show:
            print("pr", high, [w[u] for u in best6])
        return (*best, high)

    p = list(range(28))
    real = score(p, True)
    sims = [Counter(), Counter(), Counter()]
    for _ in range(trials):
        rng.shuffle(p)
        for k, v in enumerate(score(p)):
            sims[k][v] += 1
    for x, h in zip(real, sims):
        print(
            x,
            "as good",
            sum(v for k, v in h.items() if k >= x),
            "out of",
            trials,
            round((1 + sum(v for k, v in h.items() if k >= x)) / (1 + trials), 4),
        )


def extend(key, name, cipher):
    if len(name) != len(cipher):
        return None
    d = key.copy()
    for a, b in zip(name, cipher):
        if d.setdefault(a, b) != b:
            return None
    return d if len(set(d.values())) == len(d) else None


def hypothesis(d, kind, forms, combine=False, do_perm=True):
    """Seek the largest consistent substitution using arbitrary words per wheel.
    Hold split signs fixed. Re-optimize the key under every other allocation.
    Report a threshold count across all 8! placements, including the observed.
    """
    free = (0, *range(3, 10))
    words = {
        f: {
            short(w) if combine else w
            for _, k, t, _ in d[f]
            if k in ("Cc", "Lz")
            for w in t
            if plain(w)
        }
        for f in zps
    }
    vocab = [
        sorted(
            set.intersection(*(words[f] for f, sign in zip(zps, labels) if sign == s))
        )
        for s in zones
    ]
    opts = {
        (i, j): [
            (n, w)
            for n in v.split("/")
            for w in vocab[j]
            if extend({}, n, w) is not None
        ]
        for i, v in enumerate(forms)
        for j in range(len(forms))
    }

    def assign(tuples, key):
        if not tuples:
            return ()
        i, j = tuples[0]
        for n, w in opts[i, j]:
            trial = extend(key, n, w)
            if trial is None:
                continue
            u = assign(tuples[1:], trial)
            if u is not None:
                return ((i, j, n, w),) + u
        return None

    @functools.lru_cache(maxsize=240000)
    def can(tuples):
        return assign(sorted(tuples, key=lambda a: len(opts[a])), {})

    def fit(groups, k):
        good = [(i, j) for i, j in enumerate(groups) if opts[i, j]]
        for cand in combinations(good, k):
            r = can(cand)
            if r is not None:
                return r
        return None

    print(
        kind,
        "grouped" if combine else "plain",
        "indiv",
        [len(opts[i, i]) for i in range(len(zones))],
        flush=True,
    )
    for k in range(len(zones), -1, -1):
        best = fit(range(len(zones)), k)
        if best is not None:
            print("best", k, best, flush=True)
            break
    if do_perm:
        count = sum(
            fit((p[0], 1, 2, *p[1:]), k) is not None
            for p in itertools.permutations(free)
        )
        print(">= as good", count, 40320, count / 40320, flush=True)
    return k, best


def readcmp(rows):
    # T1299. Substitute 蠍 for 蝎 (absent in this data). Select 女 'woman'.
    # B = bh, T = th, D = dh. Other letters are one unit per IAST character.
    # This is a fixed transliteration model. It does not reconstruct speech.
    signs = "魚 羊 牛 婬 蟹 師子 女 秤 蠍 弓".split()
    ids = [280, 124, 603, 723, 321, 197, 192, 270, 52, 830, 27]
    spell = {
        c: next(
            row["八思巴字"]
            for row in rows
            if int(row["小韻號"]) == num and c in row["字頭"]
        )
        for c, num in zip("".join(signs), ids)
    }
    mg = ["".join(spell[c] for c in s) for s in signs]
    skt = "mīna meṣa vṛṣa miTuna karkaṭaka siṃha kanyā tulā vṛścika Danu".split()
    alt = "mīna meṣa vṛṣa/vṛṣaBa miTuna karkaṭaka/karka/karkaṭa siṃha kanyā tulā vṛścika Danu/Danuṣ/Danus".split()
    return {"Skt": skt, "MZY": [n + mg[-1] for n in mg], "SktAlt": alt, "MZYshort": mg}


def double_forms(d):
    # An entire repeated block or adjacent whole groups within a single band
    # (including the seam) or a single label. No jumping between labels.
    for f in zps:
        doubles = []
        for n, k, t, _ in d[f]:
            if k not in ("Cc", "Lz"):
                continue
            doubles.extend((n, w) for w in t if plain(w) and w == 2 * w[: len(w) // 2])
            doubles.extend(
                (n, w + " " + y)
                for w, y in zip(t, t[1:] + (t[:1] if k == "Cc" else ()))
                if plain(w) and w == y
            )
        if doubles or f == "f73v":
            print(f, "doubles", doubles)


def checks(rows):
    # An independent check that the reading pairs really occur in this table.
    def readings(ch):
        return {
            (r["小韻號"], r["八思巴字"], r["聲調"]) for r in rows if ch == r["字頭"]
        }

    for a, b, n, tonal in [
        ("弓", "宮", "27", True),
        ("壁", "畢", "169", True),
        ("危", "胃", "228", False),
    ]:
        u = [p for p in readings(a) if p[0] == n]
        v = [p for p in readings(b) if p[0] == n]
        assert (
            len(u) == len(v) == 1
            and u[0][1] == v[0][1]
            and (u[0][2] == v[0][2]) == tonal
        )
        print(a, b, u, v)


def positive(keys):
    # Supply a known independent one-to-one key on synthetic wheels.
    for model in ["Skt", "MZY"]:
        v = keys[model]
        units = sorted(set("".join(v)))
        table = dict(zip(units, string.ascii_lowercase))
        synth = {
            f: [(1, "Cc", ("".join(table[c] for c in v[zones.index(sign)]),), True)]
            for f, sign in zip(zps, labels)
        }
        count, _ = hypothesis(synth, model + " synthetic", v, False, False)
        assert count == 10


def main():
    data = read_inputs(INPUTS)
    rows = data["data.tsv"]
    checks(rows)
    print(
        "Tokens, distinct forms, distinct recurring forms, fraction of types occurring once"
    )
    chunks = get_corpus(rows, data["T21n1299.xml"])
    for n in [1, 2, 3]:
        print("T1299 grouping", n, score(["".join(w) for w in partition(chunks, n)]))
    for split in [False, True]:
        vmass(data, split)
    models = readcmp(rows)
    positive(models)
    for name in [ZL, IT, RF]:
        print(name)
        d, _ = read(data[name])
        w = ["".join(t) for n, k, t, b in d["f69v"] if k == "Ri"]
        assert len(w) == 28
        print("f69v.4-.31 clockwise", *w)
        station_tests(w)
        score_sides([x if plain(x) else "" for x in w])
        double_forms(d)
        if name != RF:
            for combine in (False, True):
                for title, forms in models.items():
                    hypothesis(d, title, forms, combine)


if __name__ == "__main__":
    main()
