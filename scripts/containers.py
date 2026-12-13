"""Look for divisions of the pharmaceutical section. See notebook 10.
Python 3.9+. Run with --data DIR for the three archived text files.
Vessel and row counts are observations. No word readings set the counts.
"""

import re
from collections import Counter, defaultdict
from itertools import permutations, product
from data408 import read_inputs, read, ZL, IT, BASE, INPUTS, plain, short

GC = "GC2a-n.txt"
INPUTS[GC] = (
    BASE + GC,
    "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
)

# Object count, plant rows and count of paragraphs in descriptive prose.
# https://www.voynich.nu/q15/index.html and q19/index.html, 2026-12-13.
# Count the lowest vessel on f89r1 as one object. Keep the unpainted
# container near the bottom of f101r. A fold does not split either side of f101.
TABLE = {
    "f88r": (3, 4, 3),
    "f88v": (3, 3, 3),
    "f89r1": (3, 3, 3),
    "f89r2": (4, 4, 3),
    "f89v2": (3, 3, 3),
    "f89v1": (2, 2, 2),
    "f99r": (4, 5, 4),
    "f99v": (4, 4, 4),
    "f100r": (2, 3, 2),
    "f100v": (1, 3, 1),
    "f101r": (3, 3, 2),
    "f101v": (3, 3, 3),
    "f102r1": (3, 3, 3),
    "f102r2": (3, 3, 3),
    "f102v2": (2, 3, 2),
    "f102v1": (2, 2, 2),
}

panels = list(TABLE)
jars, rows, prose = (dict(zip(panels, a)) for a in zip(*TABLE.values()))


def matches(actual, guess, sample=panels):
    return sum(actual[p] == guess[p] for p in sample)


def get_records(text):
    """Count all explicitly marked starts and separately count runs separated by labels."""
    pp, attrs = read(text)
    assert {p for p in pp if attrs[p].get("I") == "P"} == set(TABLE)
    starts, runs, lengths, records = {}, {}, {}, {}
    for p in panels:
        d = pp[p]
        starts[p] = [n for n, k, w, start in d if start and k.startswith("P")]
        runs[p] = sum(
            k.startswith("P") and (not i or d[i - 1][1].startswith("L"))
            for i, (n, k, w, start) in enumerate(d)
        )
        lengths[p] = sum(k.startswith("P") for _, k, _, _ in d)
        records[p] = sum(k == "Lc" for _, k, _, _ in d)
    return pp, attrs, starts, runs, lengths, records


def exch(target, controls):
    """Place the available vessel counts in all distinct orders inside each stratum."""
    bins = defaultdict(list)
    for p in panels:
        bins[controls[p]].append(p)
    fixed = 0
    dist = Counter({0: 1})
    for subset in bins.values():
        values = [jars[p] for p in subset]
        if len(set(values)) < 2:
            fixed += len(values)
        candidates = set(permutations(values))
        local = Counter(
            sum(v == target[p] for p, v in zip(subset, seq)) for seq in candidates
        )
        comb = Counter()
        for i, v in dist.items():
            for j, w in local.items():
                comb[i + j] += v * w
        dist = comb
    actual = matches(target, jars)
    high = sum(v for i, v in dist.items() if i >= actual)
    n = sum(dist.values())
    return fixed, round(sum(i * v for i, v in dist.items()) / n, 3), high, n


def length_test(pp, length, show=False):
    """Candidate sets restricted to record groups beginning with a single
    Lc record, containing Lf records before the next Lc. These are blocks
    of captions in record order, not claims about exact drawing positions.
    Exclude multiline Lc, incomplete and multiword forms. Also exclude
    f99r.6-7, two lines in a single fragment's caption.
    """
    report = []
    for p in panels:
        for i, (n, k, t, b) in enumerate(pp[p]):
            if k != "Lc" or len(t) != 1 or not plain(t[0]):
                continue
            if (p, n) in {
                ("f89r2", 29),
                ("f89r2", 30),
                ("f102r2", 13),
                ("f102r2", 14),
                ("f102r2", 15),
                ("f102v2", 1),
                ("f102v2", 2),
            }:
                continue
            forms = [t[0]]
            for m, kind, u, _ in pp[p][i + 1 :]:
                if kind == "Lc":
                    break
                if p == "f99r" and m in (6, 7):
                    continue
                if kind == "Lf" and len(u) == 1 and plain(u[0]):
                    forms.append(u[0])
            if len(forms) == 1:
                continue
            sizes = list(map(length, forms))
            longest = max(sizes)
            score = (sizes[0] == longest) / sizes.count(longest)
            chance = 1 / len(forms)
            report.append((p, n, score, chance))
            if show:
                print(p, n, forms[0], forms[1:], "credit", round(score, 3))
    for sample in (report, [x for x in report if not x[0].startswith("f99")]):
        print(
            "blocks / top credit / random",
            len(sample),
            round(sum(x[2] for x in sample), 3),
            round(sum(x[3] for x in sample), 3),
        )


def main():
    inputs = read_inputs([ZL, IT, GC])
    data = {n: get_records(t) for n, t in inputs.items()}
    text, attrs, _, runs, lines, labels = data[ZL]
    editions = {
        n[:2]: {p: len(v) for p, v in info[2].items()} for n, info in data.items()
    }
    print("panel / jar / plant rows / prose / ZL / IT / GC / ZL runs / lines / Lc")
    for p in panels:
        print(
            p,
            *TABLE[p],
            *(a[p] for a in editions.values()),
            runs[p],
            lines[p],
            labels[p],
        )
    print(
        "Totals",
        sum(jars.values()),
        sum(rows.values()),
        sum(prose.values()),
        *(sum(a.values()) for a in editions.values()),
        sum(runs.values()),
        sum(lines.values()),
        sum(labels.values()),
    )
    print("Starts in transcription order")
    for p in panels:
        print(p, *(info[2][p] for info in data.values()))
    disc = [p for p in panels if rows[p] != jars[p]]
    print("Different # jars and plant rows", disc)
    print("Vessels with no Lc labels", sum(jars[p] for p in panels if not labels[p]))
    print(
        "ZL label records, new Lc sequences",
        sum(labels.values()),
        len(re.findall(r"^<f[^>]+,@Lc>", inputs[ZL], re.M)),
    )
    targets = {**editions, "prose": prose, "runs": runs}
    for name, y in targets.items():
        print(
            name,
            "matches jars / plant rows / always three",
            matches(y, jars),
            matches(y, rows),
            matches(y, dict.fromkeys(panels, 3)),
        )
        print("differences", [(p, jars[p], y[p]) for p in panels if jars[p] != y[p]])
        print(
            "discriminating panels, matched jars",
            matches(y, jars, disc),
            "of",
            len(disc),
        )
    print(
        "All editions equal to jar count",
        sum(all(a[p] == jars[p] for a in editions.values()) for p in panels),
    )
    print(
        "Exchange counts. Fixed panels / mean matches / as many or more / total arrangements"
    )
    q = {p: attrs[p]["Q"] for p in panels}
    sheet = {p: (q[p], attrs[p]["B"]) for p in panels}
    for spec, bins in [
        ("rows and gathering", {p: (rows[p], q[p]) for p in panels}),
        ("rows and folded sheet", {p: (rows[p], sheet[p]) for p in panels}),
        ("rows and number of lines", {p: (rows[p], lines[p]) for p in panels}),
        (
            "rows, folded sheet and lines",
            {p: (rows[p], sheet[p], lines[p]) for p in panels},
        ),
        ("rows and divided text runs", {p: (rows[p], runs[p]) for p in panels}),
    ]:
        print(spec)
        for name, t in targets.items():
            print(name, *exch(t, bins))
    print("Vary the count of objects on two visually difficult panels")
    for b, c in product([3, 4], [3, 2]):
        variant = dict(jars, f89r1=b, f101r=c)
        print(
            "f89r1",
            b,
            "f101r",
            c,
            "ZL IT GC",
            *(matches(a, variant) for a in editions.values()),
        )
    for name in (ZL, IT):
        print(name, "length test. All then without the two sides of f99")
        length_test(data[name][0], len, show=True)
        print("Collapse common EVA combinations")
        length_test(data[name][0], lambda w: len(short(w)))


if __name__ == "__main__":
    main()
