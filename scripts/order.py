"""Can order learned in the herbal pages predict other sections?
Note 19 gives the plan. Python 3.9+, standard library. See also handbook.py.
"""

from collections import Counter, defaultdict
from itertools import combinations
from random import Random

from data408 import ZL, IT, read, read_inputs, plain

TRIALS = 9999


def paragraphs(d, m, subject):
    """Start at the page or a paragraph sign, retain ordinary P0 lines.
    Never join across a page. An intervening illustration is not a paragraph
    mark. For the starred test require both subject S and gathering T (20).
    """
    for p, rows in d.items():
        if m[p].get("I") != subject or (subject == "S" and m[p].get("Q") != "T"):
            continue
        lines = []
        first = None
        for n, k, ws, new in rows:
            if k.startswith("P") and new:
                if lines:
                    yield p, first, lines
                lines = []
            if k == "P0":
                if not lines:
                    first = n
                lines.append([w if plain(w) else None for w in ws])
        if lines:
            yield p, first, lines


def pairs(lines, trim=False):
    """Unordered key, orientation, two actual line indices in reading order."""
    counts = Counter(w for line in lines for w in line)
    words = [
        (w, i)
        for i, line in enumerate(lines)
        for w in (line[1:-1] if trim else line)
        if w is not None and counts[w] == 1
    ]
    for (a, i), (b, j) in combinations(words, 2):
        if i != j:
            yield ((a, b), 1, i, j) if a < b else ((b, a), -1, i, j)


def learn(train, trim=False, middle=False):
    wins, pages = defaultdict(Counter), defaultdict(set)
    for p, _, lines in train:
        for pair, sign, i, j in pairs(lines, trim):
            if middle and (i == 0 or j + 1 == len(lines)):
                continue
            wins[pair][sign] += 1
            pages[pair].add(p)
    rules = {
        pair: 1 if counts[1] > counts[-1] else -1
        for pair, counts in wins.items()
        if len(pages[pair]) >= 3 and counts[1] != counts[-1]
    }
    return rules, wins


def predict(rules, test, trim=False):
    examples = []
    for p, n, lines in test:
        votes = [
            (a, i, j, sign == rules[a])
            for a, sign, i, j in pairs(lines, trim)
            if a in rules
        ]
        if votes:
            examples.append((p, n, len(lines), votes))
    return examples


def rate(y, n):
    return "%d/%d (%.2f%%)" % (y, n, 100 * y / n) if n else "0/0"


def evaluate(examples, middle, trials=0):
    """Give each line one random priority. Pair votes therefore move together.
    Use only comparisons that can change. Edges between the same two lines
    often cancel. Exact null variance also accounts for shared endpoints.
    """
    games = []
    active = Counter()
    per_term = Counter()
    by_page = Counter()
    margin = Counter()
    d = 0
    yes = 0
    total = 0
    for p, n, size, votes in examples:
        edges = Counter()
        for pair, i, j, win in votes:
            if middle and (i == 0 or j == size - 1):
                continue
            a = 1 if win else -1
            total += 1
            yes += win
            edges[i, j] += a
            active[pair] += 1
            per_term.update(pair)
            by_page[p] += a
            margin[pair] += a
        if not edges:
            continue
        weights = [0] * size
        weighted = []
        for (i, j), v in edges.items():
            weights[i] += v
            weights[j] -= v
            weighted.append((i, j, v))
            d += v * v
        d += sum(x * x for x in weights)
        games.append((size, weighted))
    # d/3 is variance of (wins - losses). d/12 is variance of wins.
    sd = (d / 12) ** 0.5
    print(
        " middle" if middle else " all",
        rate(yes, total),
        "entries",
        len(games),
        "panels",
        len(by_page),
        "pairs",
        len(active),
        "terms",
        len(per_term),
        "null mean,sd %.2f %.2f" % (total / 2, sd),
    )
    if total:
        print(
            "  right/tie/wrong by panel",
            *(
                sum(((z > 0) - (z < 0)) == k for z in by_page.values())
                for k in (1, 0, -1)
            ),
            "by pair",
            *(
                sum(((z > 0) - (z < 0)) == k for z in margin.values())
                for k in (1, 0, -1)
            ),
        )
        omit = set(sorted(per_term, key=lambda w: (-per_term[w], w))[:2])
        left = sum(v for k, v in active.items() if not omit.intersection(k))
        net = sum(v for k, v in margin.items() if not omit.intersection(k))
        print("  omit two busiest forms", sorted(omit), rate((left + net) // 2, left))
    if trials and total:
        uniform = Random(408_019).random
        scores = []
        for _ in range(trials):
            s = 0
            for n, edges in games:
                order = [uniform() for _ in range(n)]
                for i, j, w in edges:
                    s += w if order[i] < order[j] else -w
            scores.append((s + total) // 2)
        scores.sort()
        high = sum(s >= yes for s in scores)
        print(
            "  shuffles: central 95%",
            scores[trials // 40],
            scores[trials - 1 - trials // 40],
            "at least observed",
            high,
            "of",
            trials,
            "upper tail (+1) %.4f" % ((high + 1) / (trials + 1)),
        )
        assert abs(sum(scores) / trials - total / 2) <= 6 * sd / (trials**0.5) + 1e-10
    return yes, total


def top(examples, rules, wins):
    tab = defaultdict(Counter)
    for _, _, size, votes in examples:
        for pair, i, j, win in votes:
            tab[pair][int(win)] += 1
    print("  most tested, training for/against then transfer for/against")
    for k in sorted(tab, key=lambda x: (-sum(tab[x].values()), x))[:6]:
        a, b = k if rules[k] == 1 else k[::-1]
        print("  ", a, b, wins[k][rules[k]], wins[k][-rules[k]], tab[k][1], tab[k][0])


def report(
    training, cases, trials=TRIALS, trim=False, middle_train=False, details=False
):
    rules, wins = learn(training, trim, middle_train)
    print(
        "training paragraphs",
        len(training),
        "rules",
        len(rules),
        "trim line ends",
        trim,
        "train on interior lines alone",
        middle_train,
    )
    for name, test in cases.items():
        examples = predict(rules, test, trim)
        print(name, "total entries", len(test), "lines", sum(len(e[2]) for e in test))
        all_y, all_n = evaluate(examples, False, trials)
        y, n = evaluate(examples, True, trials)
        print(
            "  all with ends fixed, observed and conditional mean",
            all_y,
            "%.1f" % (all_y - y + n / 2),
            "immovable decisions",
            all_n - n,
        )
        if details:
            top(examples, rules, wins)


def hand_check(d, m):
    print("\nExploratory controls by IVTFF H field and gathering")
    groups = {k: list(paragraphs(d, m, k)) for k in "HPSB"}
    for k, series in groups.items():
        print(
            " proposed hands",
            k,
            sorted(Counter(m[p].get("H", "?") for p, _, _ in series).items()),
        )

    def hand(series, h):
        return [v for v in series if m[v[0]].get("H") == h]

    def compact(label, examples):
        a, b, c, g = 0, 0, 0, 0
        for p, n, size, votes in examples:
            for pair, i, j, right in votes:
                a += right
                b += 1
                if i and j + 1 < size:
                    c += right
                    g += 1
        print(label, "all", rate(a, b), "middle", rate(c, g))

    for k, h in [("P", "1"), ("B", "2"), ("S", "3")]:
        use = hand(groups["H"], h)
        rest = [v for v in groups["H"] if m[v[0]].get("H") != h]
        target = hand(groups[k], h)
        for label, train in [("same", use), ("other", rest)]:
            rules, _ = learn(train)
            compact(
                f"{k} hand {h} {label} herbal training {len(train)} entries {len(rules)} rules",
                predict(rules, target),
            )
    for k in ("H", "P", "B", "S"):
        series = groups[k]
        folded = []
        for sheet in sorted({m[p]["Q"] + ":" + m[p]["B"] for p, _, _ in series}):
            test = [v for v in series if m[v[0]]["Q"] + ":" + m[v[0]]["B"] == sheet]
            train = [v for v in series if m[v[0]]["Q"] + ":" + m[v[0]]["B"] != sheet]
            rules, _ = learn(train)
            folded.extend(predict(rules, test))
        compact(k + " within subject, set aside one sheet at a time", folded)
    for k in ("O", "S"):
        target = [v for v in groups["P"] if m[v[0]]["Q"] == k]
        other = [v for v in groups["H"] if m[v[0]]["Q"] != k]
        for label, train in [("all", groups["H"]), ("different gathering", other)]:
            rules, _ = learn(train)
            compact(f"P gathering {k} vs {label} herbals", predict(rules, target))


def edge_check(suites):
    """What if the same notion changes form? Crude sensitivity test only.
    Group by everything except one or two outer transcription characters.
    Require at least three remaining. The wildcard keeps short forms apart.
    """
    print("\nExploratory: group unlike forms by their outer characters")
    for trim in [1, 2, -1, -2]:

        def key(w):
            if w is None or len(w) < 3 + abs(trim):
                return w
            return w[:-trim] + "*" if trim > 0 else "*" + w[-trim:]

        def maps(series):
            return [
                (p, n, [[key(w) for w in line] for line in lines])
                for p, n, lines in series
            ]

        train = maps(suites["H"])
        rules, _ = learn(train)
        print(
            "Hide",
            abs(trim),
            "characters at",
            "end" if trim > 0 else "start",
            "rules",
            len(rules),
        )
        for k in ("S", "P", "B"):
            print(k, end=" ")
            tally = Counter()
            for p, n, size, votes in predict(rules, maps(suites[k])):
                for pair, i, j, right in votes:
                    tally["y"] += right
                    tally["n"] += 1
                    if i and j + 1 < size:
                        tally["mid_y"] += right
                        tally["mid_n"] += 1
            print(
                "all",
                rate(tally["y"], tally["n"]),
                "middle",
                rate(tally["mid_y"], tally["mid_n"]),
            )


def main():
    source = read_inputs((ZL, IT))
    for edition, s in source.items():
        for split in (False, True):
            d, m = read(s, split)
            suites = {k: list(paragraphs(d, m, k)) for k in "HSPB"}
            training = suites.pop("H")
            print("\n", edition, "split doubtful spaces", split)
            report(training, suites, 0 if split else TRIALS, details=not split)
            if not split:
                print("Extra sensitivity checks")
                report(training, suites, 0, trim=True)
                report(training, suites, 0, middle_train=True)
                hand_check(d, m)
                edge_check({"H": training, **suites})


if __name__ == "__main__":
    main()
