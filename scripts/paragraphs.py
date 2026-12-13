"""Look for paragraph openings in jar panels, learning only outside both gatherings.
See notebook 11. All inputs are transcriptions. Python >= 3.9, stdlib only.
"""

from collections import Counter, defaultdict
from math import exp, comb, log
from itertools import permutations, product
from statistics import mean
import re
from data408 import read_inputs, read, ZL, IT
from containers import TABLE, jars, rows, panels, matches


# The only text tokens passed to the predictor are uninterrupted strings
# of EVA letters for each running line. Preserve one ? for each unreadable
# sign, take the first option of a bracket pair and drop all layout tags.
def strip(text):
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"@\d+;", "?", text)
    return re.sub("[^a-z?]", "", text)


def lines(text):
    _, attrs = read(text)
    pp = defaultdict(list)
    truth = defaultdict(list)
    keys = defaultdict(list)
    for line in text.splitlines():
        hit = re.match(r"^<(f[^.]+)\.(\d+),.P[0c]>\s*(.*)", line)
        if hit:
            p, n, s = hit.groups()
            pp[p].append(strip(s))
            truth[p].append(int("<%>" in s))
            keys[p].append(int(n))
    assert {p for p in pp if attrs[p]["I"] == "P"} == set(TABLE)
    assert all(truth[p][0] for p in panels)
    return pp, attrs, truth, keys


def variables(v, kind):
    top = max(max(map(len, v)), 1)
    result = []
    for left, right in zip(v, v[1:]):
        x = {"const": 1.0}
        if kind in ("length", "both"):
            x["previous length"] = len(left) / top
            x["next length"] = len(right) / top
        if kind in ("letters", "both"):
            if left and left[-1] != "?":
                x["ends " + left[-1]] = 1.0
            if right and right[0] != "?":
                x["opens " + right[0]] = 1.0
            x["pf after initial"] = int(bool(set(right[1:]) & set("pf")))
            x["pf previously"] = int(bool(set(left) & set("pf")))
        result.append(x)
    return result


def logistic(x):
    return 1 / (1 + exp(-x))


def fit(data):
    """Cyclic coordinate Newton updates. Unit L2 penalty except intercept."""
    y = [label for x, label in data]
    dense = defaultdict(list)
    for i, (x, label) in enumerate(data):
        for k, v in x.items():
            if v:
                dense[k].append((i, v))
    w = Counter()
    z = [0.0] * len(data)
    for _ in range(1200):
        biggest = 0.0
        for key, col in dense.items():
            g = -w[key] if key != "const" else 0
            h = 1 if key != "const" else 0
            for i, v in col:
                p = logistic(z[i])
                g += (y[i] - p) * v
                h += p * (1 - p) * v * v
            delta = max(-1.0, min(1.0, g / h))
            if abs(delta) > 0:
                for i, v in col:
                    z[i] += delta * v
            w[key] += delta
            biggest = max(biggest, abs(delta))
        if biggest < 1e-7:
            return w
    raise ValueError("did not converge")


def score(x, w):
    return logistic(sum(w[k] * v for k, v in x.items()))


def evaluate(pred, truth, keys, details):
    matches_position = positive = called = sites = better = compare = 0
    count, actual = {}, {}
    number = Counter({0: 1})
    by_panel = []
    for p in panels:
        expected = truth[p][1:]
        values = pred[p]
        assert len(values) == len(expected)
        y = [int(s >= 0.5) for s in values]
        a = sum(y)
        b = sum(expected)
        count[p] = 1 + a
        actual[p] = 1 + b
        positive += b
        called += a
        matches_position += sum(i * j for i, j in zip(y, expected))
        m = len(y)
        sites += m
        # Compare starts with nonstarts only on their own panels.
        order = [
            (values[i] > values[j]) + 0.5 * (values[i] == values[j])
            for i in range(m)
            if expected[i]
            for j in range(m)
            if not expected[j]
        ]
        if order:
            by_panel.append(mean(order))
        better += sum(order)
        compare += len(order)
        # Exact within-panel random-site comparison, matching call count.
        new = Counter()
        for k in range(max(0, a + b - m), min(a, b) + 1):
            ways = comb(b, k) * comb(m - b, a - k)
            for prev, n in number.items():
                new[prev + k] += ways * n
        number = new
        if details:
            print(
                p,
                "jars",
                jars[p],
                "rows",
                rows[p],
                "marked",
                [n for n, b in zip(keys[p], truth[p]) if b],
                "called",
                [n for n, b in zip(keys[p], [1] + y) if b],
            )
            print("  scores for all lines after first", *(f"{v:.3f}" for v in values))
    bad = [p for p in panels if rows[p] != jars[p]]
    print("sites, starts, called, recovered", sites, positive, called, matches_position)
    print(
        "exact count matches with marks / jars / plant rows",
        matches(actual, count),
        matches(jars, count),
        matches(rows, count),
    )
    print(
        "on five unequal panels, jar match / row match",
        matches(jars, count, bad),
        matches(rows, count, bad),
    )
    print(
        "within-panel ranking fraction, pair-weighted / panel-weighted",
        round(better / compare, 4),
        round(mean(by_panel), 4),
    )
    total = sum(number.values())
    print(
        "fixed # calls per panel, random mean / tail for starts recovered",
        round(sum(k * v for k, v in number.items()) / total, 4),
        "%.6g" % (sum(v for k, v in number.items() if k >= matches_position) / total),
    )


def countscore(values, shift=0):
    """log score for k-1 noninitial openings. The coefficient of z^(k-1)
    in the product of (1 + odds_i z), up to a constant common to every
    arrangement. No empirical calibration of independent events implied.
    """
    s = [1.0, 0.0, 0.0, 0.0]
    for v in values:
        odds = exp(shift) * v / (1.0 - v)
        for i in [3, 2, 1]:
            s[i] += s[i - 1] * odds
    return {i + 1: log(q) for i, q in enumerate(s)}


def rearrange(controls):
    groups = defaultdict(list)
    for p in panels:
        groups[controls[p]].append(p)
    choices = [
        sorted(set(permutations(jars[p] for p in cluster)))
        for cluster in groups.values()
    ]
    for a in product(*choices):
        yield {
            p: v
            for seq, cluster in zip(a, groups.values())
            for p, v in zip(cluster, seq)
        }


def checks(pred, truth, keys, attrs, full):
    # Added after examining the fixed .5 cutoff. Check the effect of
    # undercalling by reallocating the same number of jars among panels.
    scores = {p: countscore(pred[p]) for p in panels}
    bumped = {p: countscore(pred[p], 2) for p in panels}

    def metric(s, a):
        return sum(s[p][a[p]] for p in panels)

    actual = metric(scores, jars)
    q = {p: attrs[p]["Q"] for p in panels}
    s = {p: (q[p], attrs[p]["B"]) for p in panels}
    for l, controls in [
        ("rows + gathering", {p: (rows[p], q[p]) for p in panels}),
        ("rows + sheet", {p: (rows[p], s[p]) for p in panels}),
        ("rows + number of lines", {p: (rows[p], len(pred[p])) for p in panels}),
        ("rows + sheet + lines", {p: (rows[p], s[p], len(pred[p])) for p in panels}),
    ]:
        n = win = equal = 0
        top = -1e30
        for a in rearrange(controls):
            n += 1
            r = metric(scores, a)
            assert (
                abs(metric(bumped, a) - r - 2 * (sum(jars.values()) - len(panels)))
                < 1e-8
            )
            win += r > actual + 1e-9
            equal += abs(r - actual) < 1e-9
            if r > top:
                top = r
                best = {p: a[p] for p in panels if a[p] != jars[p]}
        print(
            "constant total", l, "better/tied/all", win, equal, n, "best changes", best
        )
    if full:
        print(
            "Ranking within each panel. Needed extra starts / found / exact sets / total missed+extra"
        )
        for title, prior in (
            ("marks", {p: sum(truth[p]) for p in panels}),
            ("jars", jars),
            ("plant rows", rows),
            ("three", dict.fromkeys(panels, 3)),
        ):
            found = correct = 0
            for p in panels:
                need = prior[p] - 1
                ids = sorted(range(len(pred[p])), key=lambda i: -pred[p][i])
                if need and need < len(ids):
                    assert pred[p][ids[need - 1]] != pred[p][ids[need]]
                right = sum(truth[p][i + 1] for i in ids[:need])
                if title == "jars":
                    ids_used = sorted(keys[p][i + 1] for i in ids[:need])
                    print(
                        "   jar-constrained",
                        p,
                        ids_used,
                        "of",
                        [n for n, b in zip(keys[p][1:], truth[p][1:]) if b],
                    )
                found += right
                correct += right == need == sum(truth[p]) - 1
            k = sum(prior.values()) - len(panels)
            print(
                title,
                k,
                found,
                correct,
                k + sum(sum(truth[p]) - 1 for p in panels) - 2 * found,
            )
        print(
            "Fixed number of all internal calls / found / jars / rows / jar hits, row hits on 5"
        )
        ranking = sorted(
            [(v, p, i + 1) for p in panels for i, v in enumerate(pred[p])], reverse=True
        )
        disc = [p for p in panels if rows[p] != jars[p]]
        for k in sorted({20, 28, 29, 31, 35}):
            assert ranking[k][0] != ranking[k - 1][0]
            cnt = Counter(p for v, p, i in ranking[:k])
            guesses = {p: 1 + cnt[p] for p in panels}
            print(
                k,
                sum(truth[p][i] for v, p, i in ranking[:k]),
                matches(guesses, jars),
                matches(guesses, rows),
                matches(guesses, jars, disc),
                matches(guesses, rows, disc),
            )
        print("Alternative threshold / total calls / found / vessel matches / rows")
        for threshold in (0.15, 0.25, 0.35, 0.45, 0.5, 0.55, 0.65, 0.75, 0.85):
            cnt = Counter(p for v, p, i in ranking if v >= threshold)
            guesses = {p: 1 + cnt[p] for p in panels}
            print(
                threshold,
                sum(cnt.values()),
                sum(truth[p][i] for v, p, i in ranking if v >= threshold),
                matches(guesses, jars),
                matches(guesses, rows),
            )


def main():
    for name, text in read_inputs([ZL, IT]).items():
        pp, attrs, truth, keys = lines(text)
        for subset, kind in [
            ("all", "both"),
            ("all", "letters"),
            ("all", "length"),
            ("herbal", "both"),
            ("hand1", "both"),
        ]:
            train = [
                p
                for p in pp
                if attrs[p]["Q"] not in ("O", "S")
                and (
                    subset == "all"
                    or subset == "herbal"
                    and attrs[p]["I"] == "H"
                    or subset == "hand1"
                    and attrs[p].get("H") == "1"
                )
            ]
            assert not set(train).intersection(panels)
            data = [
                (x, y)
                for p in train
                for x, y in zip(variables(pp[p], kind), truth[p][1:])
            ]
            print(
                name,
                subset,
                kind,
                "training panels / slots / marked openings",
                len(train),
                len(data),
                sum(y for x, y in data),
            )
            w = fit(data)
            full = subset == "all" and kind == "both"
            if full:
                print("coefficients", [(k, round(v, 3)) for k, v in sorted(w.items())])
            pred = {p: [score(x, w) for x in variables(pp[p], kind)] for p in panels}
            evaluate(pred, truth, keys, full)
            checks(pred, truth, keys, attrs, full)


if __name__ == "__main__":
    main()
