"""Do the closing habits of the starred pages recur elsewhere? Note 28.
Plan in note 27, commit 10e434af19509b26fd35714489fe9de80f7a987f.
"""

from collections import Counter
from fractions import Fraction
from data408 import ZL, IT, read, read_inputs, plain, compatible
from echoes import addr
from roles import STARS


def pools(d):
    result = {}
    for p, r in d.items():
        endings = []
        previous = None
        for i, k, w, n in r:
            if k.startswith("P") and n and previous is not None:
                endings.append(previous)
                previous = None
            if k in ["P0", "Pc", "Pr"]:
                assert w
                previous = ((p, i), w, k)
        if previous is not None:
            endings.append(previous)
        if len(endings) >= 2:
            result[p] = endings
    return result


def near(w):
    return (
        len(w) >= 2
        and all(plain(u) and len(u) >= 3 for u in w[-2:])
        and compatible(w[-1], w[-2], 1)
    )


TESTS = [
    ("final-y", lambda w: w[-1].endswith("y")),
    ("initial-ok-ot", lambda w: w[-1].startswith(("ok", "ot"))),
    ("similar-pair", near),
]


def choose(blocks, fn):
    distribution = {0: 1}
    mean = Fraction(0)
    actual = 0
    informative = 0
    count, interior = 0, 0
    for p, r in blocks.items():
        y = sum(fn(w) for a, w, k in r)
        n = len(r)
        hit = int(fn(r[-1][1]))
        count += n - 1
        interior += y - hit
        actual += hit
        informative += 0 < y < n
        mean += Fraction(y, n)
        new = Counter()
        for i, c in distribution.items():
            new[i] += c * (n - y)
            new[i + 1] += c * y
        distribution = new
    size = sum(distribution.values())
    assert mean == Fraction(sum(i * c for i, c in distribution.items()), size)
    ge = Fraction(sum(c for i, c in distribution.items() if i >= actual), size)
    return f"{actual}/{len(blocks)} other {interior}/{count} mean {float(mean):.3f} informative {informative} upper {float(ge):.6f}"


def report(title, blocks, verbose=False):
    for same in (False, True):
        pool = {
            p: [v for v in r if (not same or abs(len(v[1]) - len(r[-1][1])) <= 2)]
            for p, r in blocks.items()
        }
        print(
            title,
            "within two" if same else "all",
            "panels with alternatives",
            sum(len(r) > 1 for r in pool.values()),
            "of",
            len(pool),
        )
        for name, fn in TESTS:
            print(" ", name, choose(pool, fn))
            if verbose and not same:
                print(
                    "    hits",
                    " ".join(addr(r[-1][0]) for r in pool.values() if fn(r[-1][1]))
                    or "none",
                )


def main():
    source = read_inputs((ZL, IT))
    print(
        "Ordinary, centred and right-aligned lines. Last group in transcription order."
    )
    print(
        "One ending per panel, chosen uniformly. Columns give the number of hits at the actual close, at previous paragraph ends, expected close total, panels with both possible scores, and exact upper fraction."
    )
    for ed, text in source.items():
        for split in [False, True]:
            d, m = read(text, split)
            pp = pools(d)
            study = {
                p: r for p, r in pp.items() if p not in STARS and m[p].get("Q") != "T"
            }
            print("\n", ed, "split doubtful spaces", split)
            print(
                "Panels by illustration",
                sorted(Counter(m[p].get("I") for p in study).items()),
            )
            print(
                "Last line types",
                sorted(Counter(r[-1][2] for r in study.values()).items()),
            )
            report("Elsewhere", study, not split)
            if split:
                continue
            for k, name in [
                ("H", "Herbal"),
                ("P", "Small plants and vessels"),
                ("B", "Pools"),
            ]:
                report(name, {p: r for p, r in study.items() if m[p].get("I") == k})
            print("Extra checks")
            report(
                "Explicit P0 at the selected end",
                {p: r for p, r in study.items() if r[-1][2] == "P0"},
            )
            clean = {
                p: [v for v in r if plain(v[1][-1])]
                for p, r in study.items()
                if plain(r[-1][1][-1])
            }
            report("Legible last groups only", clean)
            report(
                "All remaining types",
                {
                    p: r
                    for p, r in study.items()
                    if m[p].get("I") not in ("H", "P", "B")
                },
            )
            selected = {p: r for p, r in study.items() if m[p].get("H") == "3"}
            report("Hand 3 outside final gathering", selected)
            # Original sample, include inset lines but stop at the end of the starred text.
            d["f116r"] = [row for row in d["f116r"] if row[0] <= 30]
            report("Original group", {p: r for p, r in pools(d).items() if p in STARS})


if __name__ == "__main__":
    main()
