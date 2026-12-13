"""When a known list keeps a variant: two side words and four paired expressions.
Read notebook 13 for assumptions. Source T1299 at 392b29 to 392c15.
"""

import re
from collections import Counter, defaultdict
from xml.etree import ElementTree as ET
from itertools import product
from data408 import read_inputs, short, ZL, IT, RF
from containers import GC
from spokes import circle_labels

# Positions count from the station of the head, not Horn.
pairs = ((8, 9), (14, 15), (17, 18), (23, 24))
switches = (False, True)


def get_names(xml):
    root = ET.fromstring(xml)
    s = "".join("".join(root.find(".//{*}body").itertext()).split())
    p = s[s.index("若先觸頭者") : s.index("若人不得本生月日者")]
    a = re.findall(r"若先?觸([^，。]+?)者?則合?屬(.)宿", p)
    assert (
        "".join(k for n, k in a)
        == "昴畢觜參井鬼柳星張翼軫角亢氐房心尾箕斗牛女虛危室壁奎婁胃"
    )
    assert len(set(k for n, k in a)) == 28
    assert [i for i, (w, k) in enumerate(a) if w[0] in "右左"] == [
        i for v in pairs for i in v
    ]
    assert all(
        a[r][0][0] == "右" and a[left][0][0] == "左" and a[r][0][1:] == a[left][0][1:]
        for r, left in pairs
    )
    print("Chinese section numbers, with first station numbered one")
    for r, left in pairs:
        print(r + 1, left + 1, a[r][1], a[left][1], a[r][0], a[left][0])
    notes = {
        e.get("n"): e.text for e in root.findall(".//{*}note") if e.get("type") == "mod"
    }
    assert notes["0392032"] == "右【大】，左【明】"
    assert notes["0392033"] == "左【大】，右【明】"
    for k in ["0392032", "0392033"] + [f"03890{i}" for i in range(16, 21)]:
        print(k, notes[k])
    return [w for w, k in a]


def make_words(names, rows):
    # Positive control. Each character uses a fixed reading. Leave three
    # unlisted characters as distinct single symbols outside the test pairs.
    d = {}
    for row in rows:
        for c in row["字頭"] + row["備選異體"]:
            d.setdefault(c, row["八思巴字"])
    missing = [i + 1 for i, w in enumerate(names) if any(c not in d for c in w)]
    print("unlisted character in position(s)", missing)
    assert missing == [13, 22, 26]
    return ["".join(d.get(c, c) for c in w) for w in names]


def ways(a, b):
    # A+X / B+X. Both A and B and the unchanged X must be nonempty.
    # This permits A and B to differ in length or to include shared material.
    return {
        (a[:-m], b[:-m]): a[-m:]
        for m in range(1, min(len(a), len(b)))
        if a != b and a[-m:] == b[-m:]
    }


def search(words, flank):
    for start, d, rev in product(range(28), [1, -1], [False, True]):
        found = defaultdict(list)
        for t, (r, left) in enumerate(pairs):
            rs, ls = (start + r * d) % 28, (start + left * d) % 28
            if t == 2 and flank:
                rs, ls = ls, rs
            a, b = words[rs], words[ls]
            if rev:
                a, b = a[::-1], b[::-1]
            for key, stem in ways(a, b).items():
                found[key].append((t, rs, ls, stem))
        high = max([len(v) for v in found.values()] or [0])
        yield (start, d, rev), high, {k: v for k, v in found.items() if len(v) == high}


def check(words):
    return [max(m for _, m, _ in search(words, flip)) for flip in switches]


def anything(words):
    # Order-free bound. How many different stems occur with the SAME two markers,
    # even if we can choose disconnected, nonadjacent pairs? Ignore side order.
    best = 0
    for v in [words, [w[::-1] for w in words]]:
        # Group shared non-empty suffixes.
        parts = defaultdict(set)
        for w in v:
            for i in range(1, len(w)):
                parts[w[i:]].add(w[:i])
        counts = Counter()
        for stem, tags in parts.items():
            tags = sorted(tags)
            counts.update((a, b) for i, a in enumerate(tags) for b in tags[:i])
        if counts:
            best = max(best, max(counts.values()))
    return best


def control(words):
    # Initially expected a unique fit. Instead the four beginning positions
    # occur at offsets 6,3,6,13 around the ring. Reflect i -> 4-i (zero based).
    # In the uniform order this reflects every pair to another in reverse order.
    # The reversal of just one of the central pairs removes the extra alignment.
    for flip in switches:
        v = words[:]
        if flip:
            v[17], v[18] = v[18], v[17]
        n = 0
        for direction, origin, reverse in product([1, -1], range(28), [False, True]):
            ring = [v[((i - origin) * direction) % 28] for i in range(28)]
            sample = [w[::-1] for w in ring] if reverse else ring
            out = [
                (m, key, where)
                for m in switches
                for key, k, where in search(sample, m)
                if k == 4
            ]
            actual = {(m, key) for m, key, where in out}
            expected = {(flip, (origin, direction, reverse))}
            if not flip:
                expected.add(
                    (flip, ((origin + 4 * direction) % 28, -direction, reverse))
                )
            assert actual == expected, (origin, direction, reverse, out, expected)
            n += 1
            if (origin, direction, reverse) == (11, -1, False):
                print(
                    "full fits for artificial example",
                    flip,
                    [(m, key, list(where)) for m, key, where in out],
                )
        print(
            "positions x directions x string orders verified",
            n,
            "flanks exchanged",
            flip,
        )
        missing_test(v)


def predict(words):
    # A missing word is in the array but its role is not given. Only a marker
    # change on a complete visible opposite member can supply a prediction.
    # A blank outside all pairs and a fit to every pair gives no prediction.
    candidates = set()
    for flip, start, d, rev in product(switches, range(28), [1, -1], [False, True]):
        rules = None
        gap = None
        for t, (r, left) in enumerate(pairs):
            rs, ls = (start + r * d) % 28, (start + left * d) % 28
            if t == 2 and flip:
                rs, ls = ls, rs
            a, b = words[rs], words[ls]
            if rev:
                a, b = a[::-1], b[::-1]
            if not a or not b:
                gap = (a, b)
                continue
            keys = set(ways(a, b))
            rules = keys if rules is None else rules & keys
            if not rules:
                break
        if not rules:
            continue
        if gap is None:
            candidates.add(None)
            continue
        a, b = gap
        for right, left in rules:
            src, dst = (right, left) if a else (left, right)
            word = a or b
            if word.startswith(src) and len(word) > len(src):
                pred = dst + word[len(src) :]
                candidates.add(pred[::-1] if rev else pred)
    return candidates


def missing_test(words):
    detail = Counter()
    for i, held in enumerate(words):
        ring = words[:]
        ring[i] = ""
        guesses = predict(ring)
        paired = i in {k for a in pairs for k in a}
        if paired:
            assert held in guesses
        else:
            assert None in guesses
        detail[
            ("paired" if paired else "unpaired", len(guesses), guesses == {held})
        ] += 1
    print(
        "one blank at a time (type, options including abstention, unique correct) and number",
        sorted(detail.items()),
    )


def toy(names):
    alphabet = {}

    def alias(s):
        return "".join(alphabet.setdefault(c, chr(65 + len(alphabet))) for c in s)

    print(
        "Book illustration. Letters stand for the first 14 individual dictionary signs encountered in the paired expressions."
    )
    for r, left in pairs:
        print(r + 1, left + 1, alias(names[r]), alias(names[left]))
    print("substitution", alphabet)
    assert len(alphabet) == 14
    labels = ["".join(alphabet.get(c, c) for c in w) for w in names]
    # Reverse the third pair and mask the last word of that pair, for the printed puzzle.
    labels[17], labels[18] = labels[18], labels[17]
    target = labels[18]
    labels[18] = ""
    print("hidden 19, single prediction", sorted(predict(labels)))
    assert predict(labels) == {target} and target == "ABCJE"


def main():
    raw = read_inputs(["data.tsv", "T21n1299.xml", ZL, IT, RF, GC])
    names = get_names(raw["T21n1299.xml"])
    for title, words in [
        ("characters", names),
        ("dictionary", make_words(names, raw["data.tsv"])),
    ]:
        print(title, "alternative order scores", check(words))
        control(words)
        if title == "dictionary":
            toy(words)
    for book in [ZL, IT, RF, GC]:
        words = circle_labels(raw[book])
        print(book, len(words), "possible readings")
        for title, versions in [("original", words)] + (
            [("grouped", [tuple(map(short, w)) for w in words])] if book != GC else []
        ):
            winners = Counter()
            for v in versions:
                a, b = check(v)
                winners[a, b, anything(v)] += 1
            print(
                title,
                "(ordinary, flanks exchanged, unordered bound): readings",
                sorted(winners.items()),
            )


if __name__ == "__main__":
    main()
