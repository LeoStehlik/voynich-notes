"""Could the figures or spokes form a literal word index? Note 26.
Use every clean transcription of each full label, then test individual
words on a spoke too. Give entries every advantage over reading order.
"""

from collections import Counter, defaultdict
import csv
from itertools import chain
from cue_source import TABLE
from cues import regroup
from order import paragraphs
from data408 import read, read_inputs, zps, ZL, IT, plain
from echoes import addr


def forms(d):
    def collect(pages, kinds):
        return [((p, i), ws) for p in pages for i, k, ws, _ in d[p] if k in kinds]

    zones = collect(zps, ["Lz"])
    assert len(zones) == 299
    yield "zodiac", zones
    for p in ("f68r1", "f68r2", "f67r2", "f68r3"):
        yield p + "-Ls", collect([p], ["Ls"])
    wheels = (
        "f67r1",
        "f67v2",
        "f67v1",
        "f68r3",
        "f68v3",
        "f68v2",
        "f68v1",
        "f69r",
        "f69v",
    )
    assert all(
        len(collect([p], ["Ri", "Ro"])) == 0
        for p in d
        if p not in (*wheels, "f57v", "f70r1")
    )
    for p in (*wheels, "f57v", "f70r1"):
        yield p + "-rays", collect([p], ["Ri", "Ro"])
    allrays = collect(wheels, ["Ri", "Ro"])
    yield "67-69-rays", allrays
    allrays = collect((*wheels, "f57v", "f70r1"), ["Ri", "Ro"])
    yield "all-rays", allrays
    yield "ray-words", [(loc, (w,)) for loc, words in allrays for w in words]


def entries(d, m, bounds):
    if bounds is not None:
        d = regroup(d, m, bounds)
    return [
        (addr((p, i)), tuple(chain.from_iterable(lines)))
        for p, i, lines in paragraphs(d, m, "S")
    ]


def assign(edges):
    """Augmenting paths for maximum bipartite matching.
    Certify by finding a vertex cover of the same size."""
    owner = {}

    def add(i, taken):
        for j in edges[i]:
            if j in taken:
                continue
            taken.add(j)
            if j not in owner or add(owner[j], taken):
                owner[j] = i
                return True
        return False

    for i in range(len(edges)):
        add(i, set())
    assert len(owner) == len(set(owner.values()))
    assert all(j in edges[i] for j, i in owner.items())
    # Reachability by alternating paths from unmatched left vertices.
    left = set(range(len(edges))) - set(owner.values())
    right = set()
    todo = list(left)
    while todo:
        i = todo.pop()
        for j in edges[i]:
            if j in right:
                continue
            right.add(j)
            assert j in owner
            if owner[j] not in left:
                left.add(owner[j])
                todo.append(owner[j])
    assert len(edges) - len(left) + len(right) == len(owner)
    assert all(
        i not in left or j in right for i, edge in enumerate(edges) for j in edge
    )
    return len(owner)


def look(queries, records):
    sizes = sorted({len(ws) for loc, ws in queries})
    start = defaultdict(list)
    anypos = defaultdict(set)
    stream = []
    for j, (key, words) in enumerate(records):
        for n in sizes:
            start[words[:n]].append(j)
            for i in range(len(words) - n + 1):
                anypos[words[i : i + n]].add(j)
        stream.append("".join(w or "?" for w in words))
    data = {}
    for loc, ws in queries:
        if ws in data:
            continue
        txt = "".join(ws)
        a = start[ws]
        b = sorted(anypos[ws])
        c = [i for i, s in enumerate(stream) if txt in s]
        assert set(a) <= set(b) <= set(c)
        data[ws] = (a, b, c)
    return data


def metric(edges):
    nonempty = sum(bool(v) for v in edges)
    one = sum(len(v) == 1 for v in edges)
    return "%d/%d/%d" % (nonempty, one, assign(edges))


def examine(d, m, bounds=None, verbose=False):
    recs = entries(d, m, bounds)
    print("  Passages", len(recs), "through f116r.30")
    # Positive check: copies of the opening words in arbitrary order.
    artificial = [((p, 1), (ws[0],)) for p, ws in recs if ws and ws[0]]
    lookup = look(artificial, recs)
    fake = [lookup[t][0] for _, t in reversed(artificial)]
    assert assign(fake) == len(artificial)
    print(
        "  Copied openings, reversed: queries",
        len(artificial),
        "found/unique/assigned",
        metric(fake),
    )
    for title, raw in forms(d):
        if not verbose and title not in [
            "zodiac",
            "f69v-rays",
            "all-rays",
            "ray-words",
        ]:
            continue
        valid = [(l, w) for l, w in raw if w and all(plain(t) for t in w)]
        q = look(valid, recs)
        matches = [[q[w][i] for l, w in valid] for i in range(3)]
        print(
            " ",
            title,
            "raw/clear/distinct",
            len(raw),
            len(valid),
            len(q),
            "opening any unspaced",
            *(metric(e) for e in matches),
        )
        if title == "zodiac":
            for (loc, ws), e in zip(valid, matches[0]):
                for i in e:
                    print("    identical opening", addr(loc), ".".join(ws), recs[i][0])
        if verbose and title in ("zodiac", "f69v-rays", "f67r1-rays"):
            print("    Exact addresses with a unique destination at word boundaries:")
            for (loc, ws), e in zip(valid, matches[1]):
                if len(e) == 1:
                    print("     ", addr(loc), ".".join(ws), recs[e[0]][0])
            seen = Counter(w for l, w in valid)
            print(
                "    repeated inscriptions",
                sorted((".".join(ws), n) for ws, n in seen.items() if n > 1),
            )
            for n in [5, 7]:
                ids = [i for i, (_, ws) in enumerate(valid) if len("".join(ws)) >= n]
                print(
                    "    length >=",
                    n,
                    len(ids),
                    " ".join(metric([e[i] for i in ids]) for e in matches),
                )
            for w in ["otaly", "otoky", "ykchdy"]:
                if (w,) in q:
                    print(
                        "    ", w, "passages in each mode", *(len(v) for v in q[(w,)])
                    )


def main():
    source = read_inputs((ZL, IT))
    with TABLE.open(encoding="utf-8") as f:
        bounds = {
            tuple(r["location"].split("."))
            for r in csv.DictReader(f)
            if r["source"] == "SPS"
        }
    print(
        "Results per condition are found / pointing to just one passage / largest one-to-one assignment."
    )
    print(
        "Labels are positions, not types. A query may contain multiple words. ? blocks matches."
    )
    for src, text in source.items():
        for split in [False, True]:
            d, m = read(text, split)
            d["f116r"] = [row for row in d["f116r"] if row[0] <= 30]
            for label, starts in [("native", None), ("SPS", bounds)]:
                print("\n", src, "separate doubtful spaces", split, "boundaries", label)
                examine(d, m, starts, not split and starts is None)
            if not split:
                print("  Sensitivity: Pc and Pr each treated as their own passage")
                extra = {
                    p: [
                        (i, "P0", ws, True) if k in ["Pc", "Pr"] else (i, k, ws, n)
                        for i, k, ws, n in r
                    ]
                    for p, r in d.items()
                }
                examine(extra, m)


if __name__ == "__main__":
    main()
