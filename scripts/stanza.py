"""A small literary comparison. Note 22. John Gower, Confessio Amantis VII,
1309-1433, Gutenberg 266. Use --poem FILE to audit the masked table against
https://www.gutenberg.org/cache/epub/266/pg266.txt (UTF-8).
"""

import argparse
from collections import Counter
import csv
import hashlib
from pathlib import Path
import re
from order import learn, predict, report, rate

DATA = Path(__file__).resolve().parents[1] / "results" / "stanzas.csv"
HIDE = {"sterre", "sterres", "herbe", "ston"}


def extract(text):
    text = text.replace("\r\n", "\n")
    s = text.index("To telle riht as he began,")
    t = text.index("Thus have I seid hou thei be founded,", s)
    verses = [
        [re.findall("[a-z]+", ln.lower()) for ln in lines.splitlines()]
        for lines in re.split(r"\n\s*\n", text[s:t].strip())
    ]
    assert len(verses) == 15 and sum(map(len, verses)) == 125
    uses = Counter(w for verse in verses for w in set(t for ln in verse for t in ln))
    # No pair involving a word on fewer than three stanzas can pass
    # the training filter. Do not retain names merely to make a concordance.
    code = {
        w: ("h" if w in HIDE else "w") + str(j)
        for j, w in enumerate(sorted(w for w, n in uses.items() if n >= 3))
    }
    start = 1309
    table = []
    for j, verse in enumerate(verses, 1):
        table.append(
            [
                str(j),
                str(start),
                "/".join(" ".join(code.get(t, "-") for t in ln) for ln in verse),
            ]
        )
        start += len(verse)
    return table


def grouped(table, hide):
    for n, start, pattern in table:
        yield n, int(start), [
            [
                None if w == "-" or (hide and w.startswith("h")) else w
                for w in ln.split()
            ]
            for ln in pattern.split("/")
        ]


def rolling(records):
    right = total = mid = tmid = with_votes = 0
    for j, entry in enumerate(records):
        rules, _ = learn(records[:j] + records[j + 1 :])
        examples = predict(rules, [entry])
        with_votes += bool(examples)
        for p, n, size, votes in examples:
            for pair, i, k, hit in votes:
                right += hit
                total += 1
                if i and k + 1 < size:
                    mid += hit
                    tmid += 1
    print(
        "Leave one stanza out, pooled all",
        rate(right, total),
        "middle",
        rate(mid, tmid),
        "stanzas with votes",
        with_votes,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--poem", type=Path)
    args = parser.parse_args()
    with DATA.open(encoding="utf-8") as f:
        rows = list(csv.reader(f))[1:]
    if args.poem:
        assert rows == extract(args.poem.read_text(encoding="utf-8"))
    print("Source table SHA-256", hashlib.sha256(DATA.read_bytes()).hexdigest())
    print("Original verse lines, slash at line break. Dashes mask rare words.")
    print("Eligible star, herb and stone terms are marked h.")
    for hide in [False, True]:
        print("\nMask group terms", hide)
        records = list(grouped(rows, hide))
        print("First seven stanzas to last eight")
        report(records[:7], {"late": records[7:]}, 9999, details=True)
        rolling(records)


if __name__ == "__main__":
    main()
