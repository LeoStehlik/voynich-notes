"""Inventory bounds and unseen forms. Every proposed spelling is literal in EVA.
A successful segmentation need not be unique, meaningful or phonetic.
Use --data DIR for a local rerun. The published numeric certificate is read
relative to this script. See note 06 for reasoning, assumptions and sources."""

import heapq
import random
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from statistics import mean

from data408 import IT, ZL, plain, read, read_inputs
from sounds import get_corpus, partition


def inventories(files, split=False):
    """Match repeated copies only up to the smaller count on each record."""
    d, m = read(files[ZL], split)
    e, _ = read(files[IT], split)

    def ind(p):
        return {(f, n, k): t for f in p for n, k, t, b in p[f]}

    a = ind(d)
    b = ind(e)
    bypanel = defaultdict(Counter)
    same = Counter()
    aligned = Counter()
    for key in sorted(a.keys() & b.keys()):
        t = a[key]
        u = b[key]
        shared = Counter(w for w in t if plain(w)) & Counter(w for w in u if plain(w))
        bypanel[key[0]].update(shared)
        if t == u and all(map(plain, t)):
            same.update(shared)
        if len(t) == len(u):
            for v, w in zip(t, u):
                if v == w and plain(v):
                    aligned[v] += 1
    co = Counter()
    for row in bypanel.values():
        co.update(row)
    samples = dict(
        agreed=co,
        aligned=aligned,
        identical=same,
        repeated=Counter({w: n for w, n in co.items() if n >= 2}),
    )
    return samples, bypanel, m


def proof(w, i):
    """Every 1- or 2-piece spelling covers offset i with a member of this set.
    Prefixes must end after i. Suffixes must start no later than i. Include w."""
    return frozenset(
        [w] + [w[:j] for j in range(i + 1, len(w))] + [w[j:] for j in range(1, i + 1)]
    )


def solve(inv):
    """Greedily select witnesses with disjoint sets of possible covering units.
    Each selected word requires at least one unit no other witness can use
    at its selected position. Any feasible selection proves a lower bound."""
    rules = {(w, i): proof(w, i) for w in inv for i in range(len(w))}
    freq = Counter(q for s in rules.values() for q in s)

    def rank(key):
        return (
            max(freq[q] for q in rules[key]),
            sum(freq[q] for q in rules[key]),
            key,
        )

    used = set()
    cert = []
    for x in sorted(rules, key=rank):
        if used.isdisjoint(rules[x]):
            cert.append(x)
            used.update(rules[x])
    return cert


def verify(inventory, witnesses):
    # Independent verifier. Enumerate the actual splits, not the prefix and
    # suffix sets from solve(). The whole spelling is also an option.
    seen = set()
    for w, pos in witnesses:
        assert w in inventory and 0 <= pos < len(w)
        possible = {w}
        for cut in range(1, len(w)):
            left, right = w[:cut], w[cut:]
            possible.add(left if pos < len(left) else right)
        assert not (possible & seen)
        seen.update(possible)
    return len(witnesses)


def check_published(inv):
    path = Path(__file__).resolve().parents[1] / "results" / "two-piece-proof.csv"
    index = sorted(inv)
    lines = path.read_text().splitlines()
    assert lines[0] == "word_index_zero_based,position_zero_based"
    refs = [tuple(map(int, t.split(","))) for t in lines[1:]]
    assert all(0 <= i < len(index) for i, j in refs)
    cert = [(index[i], j) for i, j in refs]
    assert verify(inv, cert) == 1082
    print(
        "Archived proof verified",
        len(cert),
        "appearing once",
        sum(inv[w] == 1 for w, i in cert),
    )
    print(
        "Two separate witnesses",
        [(w, i + 1, sorted(proof(w, i))) for w, i in cert if w in ("otan", "chtl")],
    )


def upper(inv):
    """Construct a feasible inventory. A full cover earns four points; a
    pending partner earns one. The final assertion checks every string directly.
    This bound needs no assumption that the heuristic is optimal."""
    links = defaultdict(list)
    rating = Counter()
    remain = set(inv)
    for w in sorted(inv):
        rating[w] += 4
        for i in range(1, len(w)):
            a, b = w[:i], w[i:]
            links[a].append((w, b))
            links[b].append((w, a))
            rating[a] += 1
            rating[b] += 1
    heap = [(-s, t) for t, s in rating.items()]
    heapq.heapify(heap)
    used = set()
    while remain:
        while heap:
            negative, t = heapq.heappop(heap)
            if t not in used and rating[t] == -negative:
                break
        else:
            raise ValueError(len(remain))
        used.add(t)
        change = {t} if t in remain else set()
        adjustments = Counter()
        for w, b in links[t]:
            if w in remain:
                if b in used:
                    change.add(w)
                else:
                    adjustments[b] += 3
        for w in sorted(change):
            remain.remove(w)
            adjustments[w] -= 4
            for i in range(1, len(w)):
                a, b = w[:i], w[i:]
                adjustments[a] -= 4 if b in used else 1
                adjustments[b] -= 4 if a in used else 1
        for a, o in adjustments.items():
            if a not in used:
                rating[a] += o
                heapq.heappush(heap, (-rating[a], a))
    for w in sorted(inv):
        assert w in used or any(
            w[:i] in used and w[i:] in used for i in range(1, len(w))
        )
    return used


def splits_up_to_three(w, cap=5):
    if len(w) <= cap:
        yield (w,)
    for i in range(1, min(cap + 1, len(w))):
        if len(w) - i <= cap:
            yield (w[:i], w[i:])
        for j in range(i + 1, min(i + cap + 1, len(w))):
            if len(w) - j <= cap:
                yield (w[:i], w[i:j], w[j:])


def options(w, dic):
    return [p for p in splits_up_to_three(w) if dic.issuperset(p)]


def triple(v, cut, cap=5):
    """Seed preferred units at a substring count threshold. In longest-first
    order choose a split using few new pieces, preferring frequent pieces.
    Return only used pieces. The cutoff is an exploratory tuning choice."""
    freq = Counter(
        w[i:j]
        for w in v
        for i in range(len(w))
        for j in range(i + 1, min(len(w), i + 5) + 1)
    )
    base = {x for x in freq if len(x) == 1 or freq[x] >= cut}
    res = {}
    added = set()
    for w in sorted(v, key=lambda x: (-len(x), x)):

        def rank(parts):
            news = set(parts) - base - added
            return (
                len(news),
                sum(1 / max(1, freq[u]) for u in sorted(news)),
                len(parts),
                max(map(len, parts)),
                parts,
            )

        p = min(splits_up_to_three(w, cap), key=rank)
        res[w] = p
        added.update(p)
    assert all(
        "".join(res[w]) == w and 1 <= len(res[w]) <= 3 and added.issuperset(res[w])
        for w in v
    )
    assert max(map(len, added)) <= cap
    return added, res, len(base)


def recombine(pool, k, rng):
    """For a group of equal-length strings, keep position-specific counts
    of (k+1)-grams by shuffling letters conditional on the previous k.
    Stored characters are drawn without replacement within each group."""
    if not pool:
        return []
    words = [w[:k] for w in pool]
    for j in range(k, len(pool[0])):
        groups = defaultdict(list)
        for w in pool:
            groups[w[j - k : j]].append(w[j])
        for xs in groups.values():
            if len(xs) > 1:
                rng.shuffle(xs)
        for i, w in enumerate(words):
            words[i] = w + groups[w[j - k : j]].pop()
    return words


def detail(co, cond, runs=200, cut=90):
    other = set(w for f in co if not cond(f) for w in co[f])
    query = set(w for f in co if cond(f) for w in co[f]) - other
    dic, used, _ = triple(other, cut, 5)
    buckets = defaultdict(list)
    for w in sorted(query):
        buckets[len(w)].append(w)

    @lru_cache(maxsize=180000)
    def accepted(w):
        return int(any(dic.issuperset(p) for p in splits_up_to_three(w)))

    hit = sum(accepted(w) for w in query)
    print(
        "train",
        len(other),
        "test",
        len(query),
        "pieces",
        len(dic),
        "pass",
        hit,
        "ambiguous",
        sum(len(options(w, dic)) >= 2 for w in query),
        flush=True,
    )
    for limit in [24, 40, 60, 120, 190]:
        units, _, _ = triple(other, limit, 5)
        print(
            "threshold, pieces, accepted, ambiguous",
            limit,
            len(units),
            sum(bool(options(x, units)) for x in query),
            sum(len(options(x, units)) > 1 for x in query),
        )
    for w in ["olkeedal", "doldam", "polkeedal"]:
        if w in query:
            print("split options", w, options(w, dic))
    for k in [0, 1, 2, 3]:
        rng = random.Random(69485)
        scores = []
        count = success = orig = 0
        for _ in range(runs):
            total = 0
            for n, v in sorted(buckets.items()):
                sims = recombine(v, k, rng)
                if _ == 0:
                    for j in range(max(n - k, 0)):
                        assert Counter(w[j : j + k + 1] for w in v) == Counter(
                            w[j : j + k + 1] for w in sims
                        )
                for w, new in zip(v, sims):
                    total += accepted(new)
                    if new in other or new in query:
                        continue
                    count += 1
                    success += accepted(new)
                    orig += accepted(w)
            scores.append(total)
        print(
            k,
            "average",
            round(mean(scores), 3),
            "range",
            min(scores),
            max(scores),
            "of novel n",
            round(count / runs, 2),
            "covered",
            round(success / count, 4) if count else None,
            "originals row",
            round(orig / count, 4) if count else None,
            flush=True,
        )


def bounds(title, inv):
    cert = solve(inv)
    print(title, len(inv), verify(inv, cert), len(upper(inv)))


def main():
    if not __debug__:
        raise SystemExit("Run without -O so the certificate is checked.")
    data = read_inputs([ZL, IT, "T21n1299.xml", "data.tsv"])
    a, co, m = inventories(data)
    b, _, _ = inventories(data, True)
    check_published(a["agreed"])
    print(
        "Each line has number of forms, necessary units, sufficient units for <=2 pieces"
    )
    for sp, sel in [("join", a), ("split", b)]:
        for title, inv in sel.items():
            bounds(sp + " " + title, inv)
    for title in ("agreed", "aligned", "identical"):
        bounds("intersection " + title, set(a[title]) & set(b[title]))
    inv = a["agreed"]
    bounds("up to 10 EVA letters", {w for w in inv if len(w) <= 10})
    original = get_corpus(data["data.tsv"], data["T21n1299.xml"])
    v = {"".join(x) for x in partition(original, 2)}
    assert len({c for run in original for c in run}) == 566
    assert verify(v, solve(v)) <= 566
    bounds("T1299 grouped into pairs, known construction with 566", v)
    for cap in (14, 5):
        used, parts, _ = triple(inv, 90, cap)
        print("Three pieces, maximum length", cap, "inventory", len(used))
        for w in ["olkeedal", "polkeedal", "okeodaly"]:
            print("Example only", w, parts[w])
    for q in ["MS", "T"]:
        print("held out quire codes", q)
        detail(co, lambda f: m[f]["Q"] in list(q))


if __name__ == "__main__":
    main()
