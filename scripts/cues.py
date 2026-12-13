"""Does the proposed cue behave like the Chinese one outside the chosen entry?
Note 23. Use --data DIR for the offline run. See cue_source.py to reconstruct
the derived table from the four original research files.
"""

from collections import Counter
import csv, hashlib, re
from statistics import median
from cue_source import CODES, FILES, SAMPLE, TABLE, offsets, winners
from data408 import read_inputs, read, ZL, IT
from containers import GC
from order import paragraphs, learn, predict, rate
from paragraphs import strip


def profile(label, rows):
    """rows is a sequence of (character count, list of 0-based offsets)."""
    empty = sum(not idx for n, idx in rows)
    one = sum(len(idx) == 1 for n, idx in rows)
    tally = Counter(4 * idx[0] // n for n, idx in rows if idx)
    fractions = [idx[0] / n for n, idx in rows if idx]
    print(
        " ",
        label,
        "occurrences",
        sum(len(idx) for n, idx in rows),
        "present",
        rate(len(rows) - empty, len(rows)),
        "zero/one/more",
        empty,
        one,
        len(rows) - empty - one,
    )
    print(
        "   first occurrence by quarter",
        *(tally[i] for i in range(4)),
        "unique and early",
        sum(len(idx) == 1 and 4 * idx[0] < n for n, idx in rows),
        "median start when present %.4f" % median(fractions),
    )


def favourable(rows):
    """Allow ANY disjoint intervals of complete lines on a single panel.
    A tally is an attainable upper bound with arbitrary omissions. For a
    fixed number of entries covering all lines the optimum can be smaller.
    Use greedily earliest finish and an independent dynamic-program check.
    """
    from itertools import accumulate
    from cue_source import SPELLINGS, LINE_FILE

    pages = {}
    for r in rows:
        key = r["location"].split(".")[0]
        if key not in pages:
            pages[key] = ([0], [])
        edges, hits = pages[key]
        start = edges[-1]
        edges.extend(start + n for n in accumulate(map(int, r["line_lengths"].split())))
        assert edges[-1] == start + int(r["length"])
        for mark in r["forms"].split():
            at, k = map(int, mark.split("."))
            hits.append((start + at, k))
    print("Line source", *LINE_FILE)
    print(
        "Held out 105v.32 to end of 105v. Retained lines",
        sum(len(lines) - 1 for lines, hs in pages.values()),
    )
    print("All choices of extra forms. The paper's group uses the first three.")
    widest = (0, "")
    for mask in range(1, 1 << len(SPELLINGS), 2):
        names = [z for i, z in enumerate(SPELLINGS) if 1 << i & mask]
        print("+".join(names))
        if mask == 31:
            profile(
                "union",
                [
                    (
                        int(r["length"]),
                        [int(t.split(".")[0]) for t in r["forms"].split()],
                    )
                    for r in rows
                ],
            )
        result = Counter()
        for edges, hits in pages.values():
            pts = [(x, x + len(SPELLINGS[k])) for x, k in hits if (1 << k) & mask]
            kinds = ("any", "once", "early", "both")
            last = Counter()
            greedy = Counter()
            dp = {k: [0] for k in kinds}
            for j in range(1, len(edges)):
                for k in kinds:
                    dp[k].append(dp[k][-1])
                for i in reversed(range(j)):
                    a, b = edges[i], edges[j]
                    found = [x for x, y in pts if a <= x and y <= b]
                    if not found:
                        continue
                    single = len(found) == 1
                    near = 4 * (found[0] - a) < b - a
                    for k, yes in zip(kinds, [True, single, near, single and near]):
                        if yes:
                            if i >= last[k]:
                                last[k] = j
                                greedy[k] += 1
                            dp[k][j] = max(dp[k][j], 1 + dp[k][i])
            for k in kinds:
                assert greedy[k] == dp[k][-1]
                result[k] += greedy[k]
        print(
            "  Maximum intervals (separate optima), any/once/early/once and early",
            *(result[k] for k in kinds),
        )
        widest = max(widest, (result["both"], "+".join(names)))
    print("Largest possible count both once and early for one of these sets", *widest)


def historical():
    print("Derived table SHA-256", hashlib.sha256(TABLE.read_bytes()).hexdigest())
    with TABLE.open(encoding="utf-8") as f:
        all_rows = list(csv.DictReader(f))
    for src, (file, digest) in FILES.items():
        rows = [r for r in all_rows if r["source"] == src]
        other = [r for r in rows if r["location"] != SAMPLE[src]]
        assert len(rows) == len(other) + 1
        print(
            "\n", src, file, digest, "records", len(rows), "after exclusion", len(other)
        )
        for i, pat in enumerate(CODES[src], 1):

            def values(r):
                return int(r["length"]), list(map(int, r["cue" + str(i)].split()))

            full = sum(len(values(r)[1]) for r in rows)
            print("  including", SAMPLE[src], "total", full)
            profile(pat, [values(r) for r in other])
        cut = len(other) // 2
        print("  Exploratory exact string search, learn", cut, "test", len(other) - cut)
        for i, w in enumerate(rows[0]["selection"].split()):

            def yes(sample):
                return sum(int(r["early_unique"][i]) for r in sample)

            print("   ", w, yes(other[:cut]), yes(other[cut:]))
        if src == "SPS":
            favourable(other)
        if src == "Feb":
            counts = Counter(r["next"] for r in other if r["next"])
            both = Counter(r["next"] + r["after"] for r in other if r["next"])
            print("  next sign after first 味", counts.most_common())
            print("  next two", both.most_common(9))
            print(
                "  甘平 after first 味",
                [
                    (k, v)
                    for k, v in sorted(
                        Counter(
                            r["location"][3]
                            for r in other
                            if r["next"] + r["after"] == "甘平"
                        ).items()
                    )
                ],
            )
            for k in ("b1.1.007", "b1.2.033", "b2.2.025"):
                (r,) = [r for r in other if r["location"] == k]
                print(
                    "   ",
                    k,
                    "cue offsets",
                    r["cue3"],
                    "after first",
                    r["next"] + r["after"],
                )
    return {tuple(r["location"].split(".")) for r in all_rows if r["source"] == "SPS"}


def same_pages(text, restrict=True):
    d, m = read(text)
    if restrict:
        d["f116r"] = [row for row in d["f116r"] if row[0] <= 30]
    return d, m


def starts(d, m):
    return {(p, str(i)) for p, i, _ in paragraphs(d, m, "S")}


def regroup(d, m, boundaries):
    out = {}
    for p, r in d.items():
        out[p] = [
            (i, k, ws, k == "P0" and (p, str(i)) in boundaries) for i, k, ws, b in r
        ]
    return out


def continuous(text):
    """Unspaced EVA for all ordinary lines. Keep ? as one unknown.
    As in the jar study, use the first alternative of bracketed forms.
    Word dividers and end-of-line spaces do not stop the search."""
    result = {}
    for line in text.splitlines():
        match = re.match(r"^<(f[^.]+)\.(\d+),.P0>\s*(.*)", line)
        if match:
            p, n, t = match.groups()
            result[p, int(n)] = strip(t)
    return result


def unspaced(d, m, text):
    source = continuous(text)
    parts = []
    for p, ls in d.items():
        if m[p].get("Q") != "T" or m[p].get("I") != "S":
            continue
        pos = 0
        for n, k, ws, b in ls:
            if k.startswith("P") and b:
                pos = 0
            if k == "P0":
                if not pos:
                    parts.append([p + "." + str(n), ""])
                    pos = n
                parts[-1][1] += source[p, n]
    assert [k for k, w in parts] == [
        p + "." + str(n) for p, n, _ in paragraphs(d, m, "S")
    ]
    assert all(w for k, w in parts)
    return [w for k, w in parts if k != SAMPLE["SPS"]]


def moved(text, other, author):
    d, m = same_pages(text)
    train = list(paragraphs(d, m, "H"))
    rules, _ = learn(train)
    for name, bd in [("Own", None), ("GC starts", other), ("SPS starts", author)]:
        dp = regroup(d, m, bd) if bd is not None else d
        exams = list(paragraphs(dp, m, "S"))
        if bd is not None:
            print("  boundaries lacking an ordinary line", sorted(bd - starts(dp, m)))
        ans = predict(rules, exams)
        print(name, len(exams), "passages (through f116r.30)")
        whole = [win for p, n, L, gs in ans for pair, i, j, win in gs]
        inside = [
            win for p, n, L, gs in ans for pair, i, j, win in gs if i and j + 1 < L
        ]
        print(
            "  Note 22 rerun, including 105v.32. All",
            rate(sum(whole), len(whole)),
            "middle",
            rate(sum(inside), len(inside)),
        )
        words = unspaced(dp, m, text)
        print("  Without 105v.32", len(words))
        for pattern in CODES["SPS"]:
            profile(pattern, [(len(w), offsets(pattern, w)) for w in words])
        if name == "Own":
            print("  Exploratory search by length, first half then second half")
            for best, n, count, k, size in winners(words, 8):
                print("   ", best, rate(n, count), rate(k, size))


def main():
    source = read_inputs((ZL, IT, GC))
    author = historical()
    alt = starts(*same_pages(source[GC]))
    print("\nAlternative passage boundaries applied to ZL and IT readings")
    print("All ordinary lines on 23 starred panels through f116r.30.")
    for name in (ZL, IT):
        print(name)
        moved(source[name], alt, author)


if __name__ == "__main__":
    main()
