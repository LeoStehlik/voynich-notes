"""Positive control for the cross-section order test, note 22.

M. Moleiro Editor, public catalogue extracts from the Paris Tacuinum sanitatis.
Use the Latin part only. No English translations or complete entries are stored.
To audit the extraction, save each cited page locally as <slug>.html and run
python3 scripts/handbook.py --pages DIR. Default reads only the masked table.
"""

import argparse
from collections import Counter
import csv
import hashlib
import html
from pathlib import Path
import re
from order import report, learn, predict, rate

DATA = Path(__file__).resolve().parents[1] / "results" / "handbook.csv"
LINK = "https://www.moleiro.com/en/books-of-medicine/tacuinum-sanitatis/miniatura/"
# A deliberately simple stop list. It may suppress a use in running text too.
STOP = set(
    "electio iuuamentum nocumentum remotio nocumenti quid generat generant auget conuenit conueniunt conueint conferunt".split()
)


def tokenize(path):
    s = path.read_bytes().decode("latin1")
    text = html.unescape(
        re.search(r'<meta name="description" content="(.*?)"', s, re.S)[1]
    )
    start = list(re.finditer(r"\belectio\b", text, re.I))
    if len(start) != 1:
        raise ValueError(f"{path.name}: expected one Latin Electio, got {len(start)}")
    return re.findall("[a-z]+|[0-9]+", text[start[0].start() :].lower())


def encode(records):
    # All words occurring on fewer than three training folios can never
    # inform a rule. Keep their places, with the identities discarded.
    freq = Counter(w for r, words in records if r["use"] == "learn" for w in set(words))
    retained = sorted(w for w, n in freq.items() if n >= 3)
    name = {w: ("h" if w in STOP else "w") + str(i) for i, w in enumerate(retained)}
    return {
        r["folio"]: " ".join(name.get(w, "-") for w in words) for r, words in records
    }


def wrap(items, length, hide, close=False):
    for r in items:
        words = r["pattern"].split()
        if hide and close:
            words = [w for w in words if not w.startswith("h")]
        coded = [None if w == "-" or (hide and w.startswith("h")) else w for w in words]
        yield r["folio"], 1, [
            coded[i : i + length] for i in range(0, len(words), length)
        ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pages", type=Path, help="optional local audit of Latin extraction"
    )
    args = parser.parse_args()
    with DATA.open(encoding="utf-8") as fp:
        rows = list(csv.DictReader(fp))
    print("Source table SHA-256", hashlib.sha256(DATA.read_bytes()).hexdigest())
    print(len(rows), "distinct entries", Counter(r["use"] for r in rows))
    assert len({r["folio"] for r in rows}) == len(rows) == 59
    if args.pages:
        entries = [
            (r, tokenize(args.pages / (r["url"].split("/")[-1] + ".html")))
            for r in rows
        ]
        patterns = encode(entries)
        assert all(patterns[r["folio"]] == r["pattern"] for r in rows)
    # Row counts are by folio, not by subject inferred from Voynichese.
    train = [r for r in rows if r["use"] == "learn"]
    test = [r for r in rows if r["use"] == "test"]
    print("Printed headings present in the masked vocabulary are prefixed h.")
    print("Tokens represented", sum(len(r["pattern"].split()) for r in rows))
    for width in [8, 6, 10]:
        for hide, close in [(False, False), (True, False), (True, True)]:
            print(
                "\nLatin, words per artificial line",
                width,
                "mask",
                hide,
                "close known gaps",
                close,
            )
            a, b = [
                list(wrap(records, width, hide, close)) for records in [train, test]
            ]
            report(a, {"other entries": b}, 9999 if width == 8 and not close else 0)
            rules, _ = learn(a)
            if width == 8:
                print("Autumn, testing the rules estimated on the early entries")
                votes = [
                    v
                    for p, n, size, items in predict(rules, b)
                    if p == "52v"
                    for v in items
                ]
                print(rate(sum(v[-1] for v in votes), len(votes)))
                if hide and not close:
                    for (left, right), i, j, correct in votes:
                        print(
                            "  earlier and later",
                            left,
                            right,
                            "lines",
                            i + 1,
                            j + 1,
                            "as predicted",
                            correct,
                        )
    print(
        "h codes mark eligible words from the heading stop list. A dash is an unidentifiable word for this test."
    )


if __name__ == "__main__":
    main()
