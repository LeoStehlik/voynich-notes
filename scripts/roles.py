"""Which pictures are given separate records? Note 25.
Ln, Lt, Lz and Ls describe the transcription. They do not settle what
an inscription belongs to. Source for marginal star counts, in page order:
https://www.voynich.nu/q20/index.html (include the small companion on 106r).
"""

from collections import Counter, defaultdict
from itertools import permutations

from data408 import read, read_inputs, zps, ZL, IT
from crescent import EDITIONS, GC
from echoes import gather, merge, group_by, role, addr
from order import paragraphs

STARS = dict(
    zip(
        "f103r f103v f104r f104v f105r f105v f106r f106v f107r f107v f108r f108v f111r f111v f112r f112v f113r f113v f114r f114v f115r f115v f116r".split(),
        [
            19,
            14,
            13,
            13,
            10,
            10,
            16,
            14,
            15,
            15,
            16,
            16,
            17,
            19,
            12,
            13,
            16,
            15,
            13,
            12,
            13,
            13,
            10,
        ],
    )
)
LEFT = tuple(range(75, 80))
ACTUAL = tuple(range(84, 79, -1))


def count(parsed):
    d, m = parsed[ZL]
    labs = {
        p: Counter(k for i, k, w, b in rows if k.startswith("L"))
        for p, rows in d.items()
    }
    print("ZL label records, illustrated sides in Quire 13")
    scopes = [p for p in d if m[p].get("Q") == "M" and m[p].get("I") == "B"]
    assert len(scopes) == 19
    for p in scopes:
        print(
            p, "sheet", m[p]["B"], "Ln Lt L0", *(labs[p][k] for k in ["Ln", "Lt", "L0"])
        )
    for role in ["Ln", "Lt", "L0"]:
        print(
            role,
            sum(labs[p][role] for p in scopes),
            "records on",
            sum(labs[p][role] > 0 for p in scopes),
            "panels",
        )
    print("f76r, omitted, has no pool figures. Metadata I =", m["f76r"]["I"])
    print("Sky, Ls", [(p, l["Ls"]) for p, l in labs.items() if l["Ls"]])
    for src, (file, _) in parsed.items():
        cnt = Counter(p for p, r in file.items() for _, k, _, _ in r if k == "Lz")
        print(
            src,
            "Zodiac Lz records",
            sum(cnt.values()),
            " ".join(p + "=" + str(cnt[p]) for p in zps),
        )
        for p in ["f75v", "f84r"]:
            row = [(i, w) for i, k, w, _ in file[p] if k == "Ln"]
            print(
                p,
                "Ln",
                len(row),
                "groups",
                sum(len(w) for i, w in row),
                "  ".join(str(i) + " " + ".".join(w) for i, w in row),
            )
    print(
        "\nStars in the margin and P0 passages. The last line range stops at 116r.30."
    )
    counts = {}
    for src in [ZL, IT, GC]:
        d, m = parsed[src]
        clipped = {**d, "f116r": [row for row in d["f116r"] if row[0] <= 30]}
        counts[src] = Counter(p for p, i, _ in paragraphs(clipped, m, "S"))
        assert set(counts[src]) == set(STARS)
    print("page stars ZL IT GC")
    for p, n in STARS.items():
        print(p, n, *(counts[t][p] for t in counts))
    print("total", sum(STARS.values()), *(sum(x.values()) for x in counts.values()))
    print(
        "panels with equal star and passage counts",
        *(sum(STARS[p] == x[p] for p in STARS) for x in counts.values()),
    )
    print("RF has no paragraph breaks marked here and is omitted from this comparison.")


def sides(right):
    return [
        ("f%d%s" % (a, i), "f%d%s" % (b, j))
        for a, b in zip(LEFT, right)
        for i, j in [("v", "r"), ("r", "v")]
    ]


def placements(labels):
    cols = defaultdict(Counter)
    for (p, n), w in labels.items():
        cols[p][w] += 1

    def totals(right, show=False):
        opportunity = pairs = 0
        for a, b in sides(right):
            pool = sum(cols[a].values()) * sum(cols[b].values())
            shared = set(cols[a]).intersection(cols[b])
            overlap = sum(cols[a][k] * cols[b][k] for k in shared)
            opportunity += pool
            pairs += overlap
            if show and pool:
                print(
                    "  ",
                    a,
                    b,
                    "possible",
                    pool,
                    "matches",
                    overlap,
                    "forms",
                    sorted(w[0] for w in shared),
                )
        return opportunity, pairs

    print(len(labels), "single-group positions")
    opportunities, hits = totals(ACTUAL, True)
    options = list(map(totals, permutations(ACTUAL)))
    generous = [n for u, n in options if u >= opportunities]
    print(
        "  actual possible",
        opportunities,
        "actual matches",
        hits,
        "all arrangements",
        len(options),
    )
    print(
        "  matched positions, distribution",
        sorted(Counter(n for u, n in options).items()),
    )
    print(
        "  at least observed matches",
        sum(n >= hits for u, n in options),
        "as many opportunities",
        len(generous),
        "both",
        sum(n >= hits for n in generous),
    )


def overlap(source, split):
    _, tabs = gather(source, split)
    joint = {l: w for l, w in merge(tabs).items() if role(l, tabs) in ["Ln", "Lt"]}
    print("\nExploratory placement, split uncertain spaces", split)
    for w, positions in group_by(joint).items():
        if len(positions) > 1:
            print("  ", w, *(addr(l) + "-" + role(l, tabs) for l in positions))
    dn = {l: w for l, w in joint.items() if role(l, tabs) == "Ln"}
    print("Ln only, shared across different panels")
    for w, positions in group_by(dn).items():
        if len({l[0] for l in positions}) > 1:
            print("  ", w, *(addr(l) for l in positions))
    placements(joint)
    print(
        "Treat the ten stacked pairs on 75v as longer captions, ineligible for a single group"
    )
    placements(
        {l: w for l, w in joint.items() if l[0] != "f75v" or not 18 <= l[1] <= 37}
    )
    print("Omit both that row and the stack of four by the lower pool")
    placements(
        {
            l: w
            for l, w in joint.items()
            if l[0] != "f75v" or not (18 <= l[1] <= 37 or 53 <= l[1] <= 56)
        }
    )
    for src in EDITIONS:
        print("Single reading", src)
        placements(
            {l: (a.text,) for l, a in tabs[src].items() if a.category in ("Ln", "Lt")}
        )


def main():
    source = read_inputs(EDITIONS)
    parsed = {t: read(source[t]) for t in EDITIONS}
    count(parsed)
    for split in [False, True]:
        overlap(source, split)


if __name__ == "__main__":
    main()
