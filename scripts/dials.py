"""Reproduce two exploratory tests of Voynich zodiac figure labels with Python 3.

    python3 dials.py
    python3 dials.py ZL3b-n.txt IT2a-n.txt

With no arguments, download these editions of IVTFF in memory from voynich.nu.
Only the standard library is needed. No files are written.

The first test asks whether complete labels recur at similar clock positions.
The second follows up a pattern noticed AFTER comparing the diagrams. It asks
how often three different matching labels would line up after allowing any
common angular displacement. It is descriptive, not a pre-registered test.

Clock readings in ZL locate figures approximately. They do not establish the
intended start of a ring, a degree scale or a mapping between rings on different
panels. IT is a second reading of the same drawings, using the same ZL positions.
A match is a shared transcription, not a translation or a sound value.
"""
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
import random
import re
import sys
import urllib.request

BASE = 'https://www.voynich.nu/data/'
EDITIONS = ('ZL3b-n.txt', 'IT2a-n.txt')
DIAL = 720  # Minutes around a 12-hour dial
SEED = 20261213
TRIALS = 50000

# Inclusive Lz locus numbers, outermost complete ring then innermost complete
# ring, from ZL's comments. Keep their listed order, even where clock estimates
# tie or disagree with order. Omit the Pisces central label, the middle ring of
# Cancer and the upper rows in Gemini, Scorpio and Sagittarius. The Gemini
# figure without a label has no Lz record. Only recorded slots are rotated.
RINGS = {
    'f70v2': ((2, 20), (22, 31)),   # Pisces
    'f70v1': ((2, 11), (13, 17)),   # First Aries panel
    'f71r':  ((2, 11), (13, 17)),   # Second Aries panel
    'f71v':  ((2, 11), (13, 17)),   # First Taurus panel
    'f72r1': ((2, 11), (13, 17)),   # Second Taurus panel
    'f72r2': ((7, 21), (23, 31)),   # Gemini
    'f72r3': ((2, 13), (27, 33)),   # Cancer
    'f72v3': ((2, 19), (21, 32)),   # Leo
    'f72v2': ((2, 19), (21, 32)),   # Virgo
    'f72v1': ((2, 21), (23, 32)),   # Libra
    'f73r':  ((6, 21), (23, 32)),   # Scorpio
    'f73v':  ((6, 21), (23, 32)),   # Sagittarius
}
UNSPLIT = [p for p in RINGS if p not in ('f70v1', 'f71r', 'f71v', 'f72r1')]


def read_text(name):
    if name.startswith(BASE):
        request = urllib.request.Request(name, headers={
            'User-Agent': 'Voynich-folio-comparison/1.0', 'Accept': 'text/plain,*/*'})
        with urllib.request.urlopen(request, timeout=30) as source:
            return source.read().decode('latin1')
    return Path(name).read_text(encoding='latin1')


def parse(text):
    labels, clock = {}, {}
    for line in text.splitlines():
        m = re.match(r'^<(f7\w+)\.(\d+),.Lz>\s*(?:<!(\d+):(\d+)>)?(.*)$', line)
        if not m:
            continue
        page, n, hour, minute, word = m.groups()
        key = (page, int(n))
        # Keep whole labels, including literal punctuation for word breaks.
        # Marked-up, uncertain or special readings keep their slots but cannot match.
        labels[key] = word if re.fullmatch(r'[a-z.,]+', word) else None
        if hour is not None:
            clock[key] = (60 * int(hour) + int(minute)) % DIAL
    return labels, clock


def rings(pages):
    return [[(page, n) for n in range(start, end + 1)]
            for page in pages for start, end in RINGS[page]]


def matches(slots, labels):
    # Consecutive pairs of rings are outer and inner. Compare outer to outer
    # and inner to inner between different panels. Count each matching pair.
    for r, s in combinations(range(len(slots)), 2):
        if r % 2 != s % 2:
            continue
        for j, a in enumerate(slots[r]):
            if labels[a] is None:
                continue
            for k, b in enumerate(slots[s]):
                if labels[a] == labels[b]:
                    yield r, j, s, k, labels[a]


def fixed_dial(labels, clock):
    slots = rings(UNSPLIT)
    times = [[clock[key] for key in ring] for ring in slots]
    pairs = list(matches(slots, labels))
    lengths = list(map(len, slots))

    def score(shift):
        hits = 0
        for r, j, s, k, _ in pairs:
            a = times[r][(j + shift[r]) % lengths[r]]
            b = times[s][(k + shift[s]) % lengths[s]]
            if min(abs(a - b), DIAL - abs(a - b)) <= 60:  # Within 30 degrees
                hits += 1
        return hits

    observed = score([0] * len(slots))
    rng = random.Random(SEED)
    # Independently rotate each ring by a uniform number of recorded slots.
    # This preserves cyclic order, repetitions, omissions and clock estimates.
    total = sum(score([rng.randrange(n) for n in lengths]) for _ in range(TRIALS))
    kept = sum(labels[key] is not None for ring in slots for key in ring)
    print('Fixed dial, eight unsplit signs:', sum(lengths), 'slots,', kept, 'plain labels')
    print('Within 30 degrees:', observed, 'of', len(pairs), 'equal-label pairs')
    print('Mean count over', TRIALS, 'independent rotation trials:', round(total / TRIALS, 4))


def shifted_dial(labels, clock):
    # Search all 66 pairs, now including split panels. Conditioning on the
    # contents of each ring leaves only one pair with three distinct repeats.
    # The search statistic counts distinct labels, not pairs of occurrences.
    candidates = []
    for a, b in combinations(RINGS, 2):
        slots = rings([a, b])
        shared = defaultdict(list)
        for r, j, s, k, word in matches(slots, labels):
            shared[word].append((r, j, s, k))
        if len(shared) >= 3:
            candidates.append((a, b, slots, shared))
    if len(candidates) != 1:
        raise ValueError('Expected exactly one qualifying pair in these IVTFF editions.')
    a, b, slots, shared = candidates[0]
    print('Exploratory offset, only pair with at least three shared labels:', a, b)
    for word, locations in shared.items():
        for r, j, s, k in locations:
            x, y = slots[r][j], slots[s][k]
            delta = (clock[y] - clock[x] + DIAL // 2) % DIAL - DIAL // 2
            print(f'  {word}: {a}.{x[1]} to {b}.{y[1]}, {delta / 2:+g} degrees')

    def compact(t):
        # Allow any phase, including arcs that wrap through 12 o'clock. An
        # arc containing three shifts can start at its first observed shift.
        # Any occurrence can count, but each label gets at most one vote.
        shifts = [[(t[s][k] - t[r][j]) % DIAL for r, j, s, k in occurrences]
                  for occurrences in shared.values()]
        for group in shifts:
            for start in group:
                if sum(any((d - start) % DIAL <= 30 for d in items)
                       for items in shifts) >= 3:  # Arc width of 15 degrees
                    return True
        return False

    times = [[clock[key] for key in ring] for ring in slots]
    rotations = [[t[i:] + t[:i] for i in range(len(t))] for t in times]
    hits = total = 0
    for rotated in product(*rotations):
        total += 1
        hits += compact(rotated)
    print('Shifts for three distinct labels fit a 15-degree arc in the original:', compact(times))
    print(f'All independent cyclic rotations: {hits}/{total} ({hits / total:.2%})')
    print('The arc width and follow-up question were chosen after seeing the data.')


def main(args):
    if len(args) not in (0, 2):
        raise SystemExit('Usage: python3 dials.py [ZL3b-n.txt IT2a-n.txt]')
    first, second = args or [BASE + f for f in EDITIONS]
    zl, clock = parse(read_text(first))
    it, _ = parse(read_text(second))
    if len(zl) != 299 or set(zl) != set(it) or len(clock) != 298:
        raise ValueError('Expected ZL3b-n then IT2a-n, with clock marks in the first file.')
    for edition, labels in zip(EDITIONS, (zl, it)):
        print('\n' + edition)
        fixed_dial(labels, clock)
        shifted_dial(labels, clock)


if __name__ == '__main__':
    main(sys.argv[1:])
