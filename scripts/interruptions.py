"""Can the transcription locate a drawing interruption? See research note 07.

One true gap per prediction line. Each held-out gathering is excluded from
training. All calculations use named public readings and the standard library.
"""

from collections import Counter
from dataclasses import dataclass
from math import log2, prod
import re
from statistics import mean
from data408 import IT, RF, ZL, plain, read, read_inputs, short


def parse_lines(text, split=False):
    _, fd = read(text, split)
    for line in text.splitlines():
        row = re.match(r"^<(f[^.]+)\.(\d+),.(P0)>\s*(.*)", line)
        if not row:
            continue
        f, n, k, t = row.groups()
        norm = re.sub(r"<[!@][^>]*>|<%>|<\$>", "", t).replace("<~>", "<->")
        words = []
        cuts = set()
        for j, part in enumerate(norm.split("<->")):
            if j:
                cuts.add(len(words))
            words.extend(
                w for w in part.replace(",", "." if split else "").split(".") if w
            )
        if set((0, len(words))) & cuts or len(cuts) != norm.count("<->"):
            continue
        yield f, int(n), fd[f], words, cuts, "<%>" in t


def compare(rows):
    # Contrast gap and non-gap words beginning in o or qo, excluding line
    # starts. The second word after a gap must not immediately follow
    # a new interruption.
    slots = []
    for f, n, fd, w, cuts, _ in rows:
        for i, v in enumerate(w):
            if not i or not plain(v) or not v.startswith(("o", "qo")):
                continue
            prefix = v[0] == "q"
            slots.append(
                dict(
                    panel=f,
                    record=n,
                    h=fd.get("H"),
                    has_gap=bool(cuts),
                    gap=i in cuts,
                    second=i - 1 in cuts,
                    q=prefix,
                    body=v[int(prefix) :],
                    previous=w[i - 1][-1] if plain(w[i - 1]) else None,
                    last=i + 1 == len(w),
                )
            )
    rates = Counter()
    for r in slots:
        if not r["has_gap"]:
            continue
        pos = 0 if r["gap"] else 1 if r["second"] else 2
        rates[pos, r["q"]] += 1
    print(
        "q count / all o or qo after break, one later and elsewhere on those lines",
        [(rates[j, True], rates[j, False] + rates[j, True]) for j in range(3)],
    )
    # Within each stratum keep the number of q forms and number of
    # interruptions fixed. Ignore comparisons with no possible variation.
    print(
        "matched by | informative strata / after gap / observed q / expected q / fewer / more"
    )
    for keys in (
        "panel record",
        "panel record previous",
        "h body",
        "h body previous",
        "panel body",
        "panel body previous",
    ):
        fields = keys.split()
        cells = {}
        for r in slots:
            if "previous" in fields and r["previous"] is None:
                continue
            k = tuple(r[i] for i in fields)
            cells.setdefault(k, Counter())[r["gap"], r["q"]] += 1
        useful = total = obs = low = high = 0
        exp = 0.0
        for cell in cells.values():
            a, b, c, d = [cell[g, q] for g in [True, False] for q in [True, False]]
            if a * d + b * c == 0:
                continue
            useful += 1
            total += a + b
            obs += a
            exp += (a + b) * (a + c) / (a + b + c + d)
            low += a * d < b * c
            high += a * d > b * c
        print(keys, useful, total, obs, round(exp, 3), low, high)


def features(w):
    n = len(w)
    ink = sum(map(len, w)) + n - 1
    spent = 0
    x = []
    for i, (left, right) in enumerate(zip(w, w[1:]), 1):
        spent += len(left)
        x.append(
            (
                int(10 * (i - 0.5) / (n - 1)),
                int(10 * (spent + 0.5) / ink),
                min(7, len(left)),
                min(7, len(right)),
                left[-1],
                right[0],
                left[0],
                right[-1],
            )
        )
        spent += 1
    return tuple(x)


@dataclass
class Example:
    page: str
    record: int
    q: str
    w: tuple
    truth: int
    x: tuple


def examples(rows, nmin=5, grouped=False, singles=True):
    u = []
    for f, n, fd, w, cuts, start in rows:
        if len(cuts) != 1 or len(w) < nmin or not all(plain(v) for v in w):
            continue
        if grouped:
            w = [short(v) for v in w]
        if not singles and min(map(len, w)) <= 1:
            continue
        x = features(w)
        u.append(Example(f, n, fd["Q"], tuple(w), next(iter(cuts)) - 1, x))
    return u


models = {
    "uniform": (),
    "position": (0,),
    "ink": (1,),
    "lengths": (2, 3),
    "geometry": (1, 2, 3),
    "first": (5,),
    "geo_start": (1, 2, 3, 5),
    "near": (1, 2, 3, 4, 5),
    "far": (1, 2, 3, 6, 7),
    "both": (1, 2, 3, 4, 5, 6, 7),
}


def training(xs):
    """For each feature value take (hits+1)/(expected+1), the expectation
    being one gap placed uniformly among every line's possible sites."""

    a = Counter()
    b = Counter()
    for row in xs:
        for i, col in enumerate(row.x):
            for j, v in enumerate(col):
                if i == row.truth:
                    a[j, v] += 1
                b[j, v] += 1 / len(row.x)
    return {key: (a[key] + 1) / (b[key] + 1) for key in b}


def predict(row, w, ind):
    raw = [prod(w.get((j, col[j]), 1) for j in ind) for col in row.x]
    return [v / sum(raw) for v in raw]


def measure(probs, truth):
    best = max(probs)
    hit = (best - probs[truth] < 1e-12) / sum(best - p < 1e-12 for p in probs)
    s = log2(len(probs) * probs[truth])
    return hit, s


def evaluate(exs):
    """Refit counts for each set of training quires, never using the test quire."""
    tests = []
    for q in sorted(set(r.q for r in exs)):
        d = training([r for r in exs if r.q != q])
        for r in exs:
            if r.q == q:
                tests.append(
                    (r, {name: predict(r, d, m) for name, m in models.items()})
                )
    return tests


def report(tests, show=None):
    print(
        len(tests),
        "records",
        len(set(r.page for r, t in tests)),
        "panels",
        len(set(r.q for r, t in tests)),
        "quires",
    )
    for key in show or tests[0][1]:
        hits, scores = zip(*(measure(d[key], r.truth) for r, d in tests))
        print(key, round(100 * mean(hits), 2), round(mean(scores), 4))


def details(tests):
    print(
        "First picture. For each reading, the gaps are numbered after groups 1 through n-1."
    )
    print(
        "record | actual position | estimated position by geometry and by adjacent letters"
    )
    for r, d in tests:
        if r.page == "f99v":
            print(
                r.record,
                r.truth + 1,
                *(d[k].index(max(d[k])) + 1 for k in ("geometry", "near")),
                *r.w,
            )
    print(
        "Information in bits over uniform guessing by held-out gathering. Size, geometry, near, far."
    )
    for q in sorted(set(r.q for r, d in tests)):
        sub = [(r, d) for r, d in tests if r.q == q]
        print(
            q,
            len(sub),
            *[
                round(mean(measure(d[m], r.truth)[1] for r, d in sub), 3)
                for m in ["geometry", "near", "far"]
            ],
        )
    print("Only the gatherings with the two photographs")
    report(
        [(r, d) for r, d in tests if r.q in ("M", "S")],
        ["uniform", "geometry", "near", "far"],
    )


def main():
    data = read_inputs([ZL, IT, RF])
    collections = []
    for name, t in data.items():
        print(name)
        rows = list(parse_lines(t))
        compare(rows)
        herbs = {f for f, n, fd, w, cuts, start in rows if fd.get("I") == "H"}
        clear = examples(rows)
        tests = evaluate(clear)
        print(
            "Top-choice credit in percent, then information in bits over uniform guessing"
        )
        report(tests)
        details(tests)
        collections.append(clear)
        for label, alt in [
            ("separate uncertain spaces", examples(parse_lines(t, True))),
            ("group common EVA sequences", examples(rows, grouped=True)),
            ("omit lines containing single EVA letters", examples(rows, singles=False)),
            ("at least 7 groups", examples(rows, nmin=7)),
            ("only herbal", [r for r in clear if r.page in herbs]),
        ]:
            print(label)
            report(evaluate(alt), ["uniform", "geometry", "near", "far"])

    # Assess transcription dependence on strictly identical eligible lines.
    def key(r):
        return r.page, r.record, r.w, r.truth

    common = set(key(r) for r in collections[0]).intersection(
        *(set(key(r) for r in records) for records in collections[1:])
    )
    print("Exactly agreed lines in three readings")
    report(evaluate([r for r in collections[0] if key(r) in common]))
    print("Examples from first reading with entire quire removed")
    for r, d in evaluate(collections[0]):
        if (r.page, r.record) in {("f99v", 38), ("f7v", 8), ("f82r", 1), ("f75r", 13)}:
            print(r.page, r.record, *r.w, "truth", r.truth + 1)
            for k in ("geometry", "near"):
                print(k, *(round(p, 4) for p in d[k]))


if __name__ == "__main__":
    main()
