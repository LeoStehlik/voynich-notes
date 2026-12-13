"""Twelve sectors and seven isolated inscriptions, Yale MS 408, folio 67r2.
All comparisons are exploratory. Use note 09 for sources and interpretation.
"""

from itertools import combinations
import re
from data408 import read_inputs, read, ZL, IT, RF, plain, zps, labels

# Sector 1 has record 15 and the red crescent just above nine o'clock.
# Follow the twelve blocks in IVTFF order, clockwise. Indices below start at zero.
CRESCENTS = "RYRYRYYRRYRY"
EXTRA = {0: 15, 2: 22, 4: 28, 5: 31, 6: 34, 7: 37, 10: 47}
# Conventional domiciles from Aries, before adding any outer planets.
SIGNS = "Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
RULERS = "Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
EXALT = {0, 1, 3, 5, 6, 9, 11}


def pairs(k):
    return [((k - j) % 12, (k + 1 + j) % 12) for j in range(6)]


def colour(k, seq=CRESCENTS):
    return sum(seq[i] != seq[j] for i, j in pairs(k))


def signature(k, marked):
    # The first pair has two single-sign rulers, the other five have two houses each.
    a, b = pairs(k)[0]
    return (
        a in marked
        and b in marked
        and all((i in marked) != (j in marked) for i, j in pairs(k)[1:])
    )


def axes(marked):
    return {k % 6 for k in range(12) if signature(k, marked)}


def fits(marked, exact=False):
    for start in range(12):
        for direction in (1, -1):
            keys = {j: (start + j * direction) % 12 for j in sorted(marked)}
            if (
                set(keys.values()) == EXALT
                if exact
                else len({RULERS[v] for v in keys.values()}) == 7
            ):
                yield keys


def options(text):
    m = re.search(r"\[([^]]+)\]", text)
    if not m:
        return {text} if plain(text) else set()
    return set().union(
        *(options(text[: m.start()] + x + text[m.end() :]) for x in m[1].split(":"))
    )


def counts():
    H = set(EXTRA)
    print("Sector numbers", [s + 1 for s in sorted(H)])
    print("Crescent colours", CRESCENTS)
    print("Unlike pairs for each possible axis", [colour(i) for i in range(6)])
    print("Colour folds after sector", [i + 1 for i in range(6) if colour(i) == 6])
    print(
        "Domicile folds with two singles after sector",
        [i + 1 for i in range(12) if signature(i, H)],
    )
    print(
        "Paired sectors beginning with luminaries",
        [(i + 1, j + 1) for i, j in pairs(6)],
    )
    sols = list(fits(H))
    print("Exaltation placements", len(list(fits(H, True))))
    for sol in sols:
        print("Domiciles", [(j + 1, SIGNS[v], RULERS[v]) for j, v in sol.items()])
    assert {tuple(RULERS[v] for v in x.values()) for x in sols} == {
        ("Saturn", "Jupiter", "Venus", "Mercury", "Moon", "Sun", "Mars"),
        ("Saturn", "Jupiter", "Venus", "Mercury", "Sun", "Moon", "Mars"),
    }
    for desc, sets in [
        ("All sets of seven", [set(x) for x in combinations(range(12), 7)]),
        ("Whole rotations", [{(k + j) % 12 for k in H} for j in range(12)]),
        (
            "Keep the five two-line blocks and choose two three-line blocks",
            [{0, 4, 5, 6, 7} | set(xs) for xs in combinations([1, 2, 3, 8, 9, 10], 2)],
        ),
    ]:
        print(
            desc,
            "total / any domicile fit / shares the colour axis / same end as the original",
        )
        print(
            len(sets),
            sum(bool(axes(x)) for x in sets),
            sum(0 in axes(x) for x in sets),
            sum(signature(6, x) for x in sets),
        )
        if desc.startswith("All"):
            assert all(bool(list(fits(x))) == bool(axes(x)) for x in sets)
    return sols


def analyse(d, sols, split):
    blocks = []
    values = {}
    isolated = {}
    for n, k, ws, _ in d["f67r2"]:
        if n < 13 or n > 51:
            continue
        if k == "L0":
            isolated[len(blocks) - 1] = n
            values[len(blocks) - 1] = options("".join(ws))
        elif k == "Pb":
            if n in [13, 16, 19, 23, 26, 29, 32, 35, 38, 41, 44, 48]:
                blocks.append([])
            blocks[-1].append(set(v for v in ws if plain(v)))
    assert isolated == EXTRA
    assert list(map(len, blocks)) == [2, 3, 3, 3, 2, 2, 2, 2, 3, 3, 3, 4]
    texts = [set.union(*b) for b in blocks]
    overlaps = [sum(len(texts[i] & texts[j]) for i, j in pairs(k)) for k in range(6)]
    print("Shared distinct paragraph words by axis", overlaps)
    print(
        "Each pair on the matching axis",
        [sorted(texts[i] & texts[j]) for i, j in pairs(6)],
    )
    # Full concatenated inscription vs a complete word or complete label in
    # later signs. For split signs allow either half. No automatic edits.
    print("sector / isolated inscription / signs predicted / exact hits")
    for j, dset in values.items():
        rulers = {RULERS[x[j]] for x in sols}
        predicted = [sign for sign, ruler in zip(SIGNS, RULERS) if ruler in rulers]
        hits = []
        for f, sign in zip(zps, labels):
            for n, k, w, _ in d[f]:
                if not (k.startswith("C") or k == "Lz"):
                    continue
                vals = set(w)
                if k == "Lz":
                    vals.add("".join(w))
                if dset & vals:
                    hits.append((sign, f, n))
        print(j + 1, sorted(dset), predicted, hits)
    endings = [sorted({z[-1] for z in v}) for v in values.values()]
    print("Final letters of readings", endings)


def main():
    sols = counts()
    data = read_inputs([ZL, IT, RF])
    for name, t in data.items():
        for split in [False, True]:
            print(name, "split" if split else "join")
            analyse(read(t, split)[0], sols, split)


if __name__ == "__main__":
    main()
