"""Known-answer test of the unsupervised spelling method in note 06.

This uses a mechanically encoded historical Chinese text. It removes no
actual syllable boundaries in the Voynich manuscript because none are known.
"""

import re
import random
from itertools import groupby
from collections import Counter, defaultdict
from functools import lru_cache
from statistics import mean
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from data408 import read_inputs
from sounds import get_corpus, partition
from units import options, triple, recombine


def daytest(data):
    """Use the text of the first calendar and the explicit second rule.
    This checks the arithmetic in T1299, not the actual state of the sky."""
    body = ET.fromstring(data["T21n1299.xml"]).find(".//{*}body")
    text = "".join(body.itertext())
    rows = re.findall(r"[一二三四五六七八九十]+日　([㐀-鿿]{12})", text)
    assert len(rows) == 30 and all(len(set(col)) == 28 for col in zip(*rows))
    # Taisho 21, 394c22-395a04. Move the final item (first month) to the front.
    anchor = "翼角氐心箕女室婁昴觜鬼星"
    seq = "角亢氐房心尾箕斗女虛危室壁奎婁胃昴畢觜參井鬼柳星張翼軫"
    assert len(set(seq)) == 27
    assert "五月名箕月" in text

    def station(month, day):
        return seq[(seq.index(anchor[month - 1]) + day - 15) % len(seq)]

    assert "".join(station(2, j) for j in range(13, 18)) == "翼軫角亢氐"
    path = "".join(station(5, j) for j in range(15, 7, -1))
    print(
        "Month 5 day 8. 28-station table, 27-station calculation",
        rows[7][4],
        station(5, 8),
    )
    print("Days 15 down to 8, second rule", path)
    assert path == "箕尾心房氐亢角軫" and rows[7][4] == "張"
    print(
        "Literal same month and day agreements out of 360 slots",
        sum(
            rows[d - 1][m - 1] == station(m, d)
            for m in range(1, 13)
            for d in range(1, 31)
        ),
    )
    # T 392c17-19 and 398b21-24. Normalize the Sun and Moon variants.
    text = "".join(text.split())
    short = text[text.index("凡軫星") :].split("此等七日")[0]
    long = text[text.index("太陽直日，月與軫合") :].split("已上名甘露日")[0]
    first = [
        (a[-1], s)
        for s, a in re.findall(
            "([軫畢星尾柳鬼房])[星宿]([大太]?[陽陰土火水木金])直", short
        )
    ]
    last = [
        (a[-1], s)
        for a, s in re.findall(
            "([大太]?[陽陰土火水木金])曜?直日，月與([軫畢星尾柳鬼房])合", long
        )
    ]
    assert len(first) == len(last) == len(set(last)) == 7 and set(first) == set(last)
    print("First and second weekday lists in their own orders", first, last)
    assert dict(last)["陽"] == path[-1]
    # Foreign names as printed in the Taisho Chinese text.
    names = re.findall("波斯名([㐀-鿿]+)，天竺名", text)
    print(
        "Common Persian tail in the Chinese manual",
        sum(s.endswith("森勿") for s in names),
        "out of",
        len(names),
    )
    assert len(names) == 7 and all(s.endswith("森勿") for s in names)


def parts(data):
    xml = data["T21n1299.xml"]
    rows = data["data.tsv"]
    allchunks = get_corpus(rows, xml)
    root = ET.fromstring(xml)
    b = root.find(".//{*}body")
    mark = "§"
    assert mark not in xml
    sep = [
        e
        for e in b.iter()
        if e.tag.endswith("}milestone")
        and e.get("n") == "2"
        and e.get("unit") == "juan"
    ]
    assert len(sep) == 1
    sep[0].tail = mark + (sep[0].tail or "")
    for e in b.iter():
        if e.tag.split("}")[-1] in {"note", "mulu", "rdg", "figDesc"}:
            tail = e.tail
            e.clear()
            e.tail = tail
    v1, v2 = "".join(b.itertext()).split(mark)
    a, c = [
        get_corpus(rows, "<text><body>" + escape(v) + "</body></text>")
        for v in (v1, v2)
    ]

    def cat(z):
        return [s for c in z for s in c]

    assert cat(a + c) == cat(allchunks)
    assert max(map(len, cat(a + c))) <= 5
    print(
        "number of syllables",
        len(cat(a)),
        len(cat(c)),
        "spelling types",
        len(set(cat(a))),
        len(set(cat(c))),
        len(set(cat(a + c))),
    )
    # Keep the characters for one worked example. Verify the re-encoding.
    table = {}
    for row in rows:
        for char in row["字頭"] + row["備選異體"]:
            if "㐀" <= char <= "鿿":
                table.setdefault(char, row)
    source = [
        list(group)
        for line in re.findall("[㐀-鿿]+", "".join(v2.split()))
        for mapped, group in groupby(line, key=lambda char: char in table)
        if mapped
    ]
    assert [[table[char]["八思巴字"] for char in run] for run in source] == c
    return a, c, source, table


def experiment(a, c, source, table, n, runs=200, cut=90):
    # Split into consecutive groups of n syllables, restarting at the volume
    # boundary. Keep short last groups at run ends. Only unique strings count.
    pa = partition(a, n)
    pb = partition(c, n)
    train = {"".join(x) for x in pa}
    gold = defaultdict(set)
    for p in pb:
        if "".join(p) not in train:
            gold["".join(p)].add(p)
    query = sorted(gold)
    print(
        "group length",
        n,
        "training",
        len(train),
        "new",
        len(query),
        "multiple known parses",
        sum(len(s) > 1 for s in gold.values()),
    )
    units = {p for x in pa for p in x}
    known = {p for x in pa + pb for p in x}
    guessed = triple(train, cut, 5)[0]
    print(
        "inferred units also actual in training",
        len(guessed & units),
        "of",
        len(guessed),
    )
    if n == 3:
        loc = partition(source, n).index(tuple("甘露日"))
        example = pb[loc]
        word = "".join(example)
        choice = options(word, guessed)
        assert word in gold and len(choice) == 1
        print(
            "甘露日 units and code point counts",
            example,
            list(map(len, example)),
            "only inferred",
            choice[0],
            list(map(len, choice[0])),
        )
        print("group IDs", *[table[c]["小韻號"] for c in "甘露日"])
        assert list(map(len, example)) == [2, 2, 2] and list(map(len, choice[0])) == [
            1,
            3,
            2,
        ]
    targeted = [w for w in query if len(gold[w]) == 1 and len(next(iter(gold[w]))) == n]
    cutdown = {w: [p for p in options(w, guessed) if len(p) == n] for w in targeted}
    print(
        "If told exactly",
        n,
        "units on full groups, sample / parseable / just one / just one and correct",
        len(targeted),
        sum(bool(s) for s in cutdown.values()),
        sum(len(s) == 1 for s in cutdown.values()),
        sum(len(s) == 1 and s[0] in gold[w] for w, s in cutdown.items()),
    )
    dictionaries = [
        ("inferred", guessed),
        ("training syllables", units),
        ("all syllables", known),
    ]
    for label, d in dictionaries:
        opt = {w: options(w, d) for w in query}
        true = sum(any(p in gold[w] for p in opt[w]) for w in query)
        print(
            label,
            len(d),
            "pass",
            sum(bool(s) for s in opt.values()),
            "ambiguous",
            sum(len(s) > 1 for s in opt.values()),
            "gold among guesses",
            true,
            "only guess true",
            sum(len(s) == 1 and s[0] in gold[w] for w, s in opt.items()),
        )
    buckets = defaultdict(list)
    for w in query:
        buckets[len(w)].append(w)

    @lru_cache(maxsize=250000)
    def score(w):
        return tuple(bool(options(w, d)) for label, d in dictionaries)

    for k in (0, 1, 2):
        rng = random.Random(69485)
        saves = []
        for _ in range(runs):
            examples = []
            for size, v in sorted(buckets.items()):
                sim = recombine(v, k, rng)
                if _ == 0:
                    for j in range(max(size - k, 0)):
                        assert Counter(w[j : j + k + 1] for w in v) == Counter(
                            w[j : j + k + 1] for w in sim
                        )
                examples.extend(sim)
            assert len(examples) == len(query)
            saves.append(tuple(map(sum, zip(*(score(w) for w in examples)))))
        print(
            "order",
            k,
            "mean (range) for inferred, training, all",
            [(round(mean(z), 3), min(z), max(z)) for z in zip(*saves)],
        )
    for lim in (24, 40, 60, 120, 190):
        d = triple(train, lim)[0]
        opt = {w: options(w, d) for w in query}
        print(
            "limit, inferred pieces, recovered gold boundary, accepted",
            lim,
            len(d),
            sum(any(p in gold[w] for p in opt[w]) for w in query),
            sum(bool(s) for s in opt.values()),
        )


def main():
    data = read_inputs(["T21n1299.xml", "data.tsv"])
    daytest(data)
    a, c, source, table = parts(data)
    for n in (2, 3):
        experiment(a, c, source, table, n)


if __name__ == "__main__":
    main()
