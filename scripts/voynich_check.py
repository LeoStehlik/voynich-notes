"""Reproduce three Voynich comparisons using Python 3 and the public IVTFF files.
With no arguments this script retrieves the two specified editions from voynich.nu.
Alternatively, supply one or more local IVTFF filenames as arguments.
No files are written. Only the standard library is needed.
"""
from collections import Counter, defaultdict
from itertools import groupby, permutations
from pathlib import Path
from math import comb
import re
import sys
import urllib.request

EDITIONS = ['ZL3b-n.txt', 'IT2a-n.txt']
BASE = 'https://www.voynich.nu/data/'

def read_text(name):
    if name.startswith(BASE):
        request = urllib.request.Request(name, headers={"User-Agent":"Voynich-folio-comparison/1.0", "Accept":"text/plain,*/*"})
        with urllib.request.urlopen(request, timeout=30) as source:
            return source.read().decode('latin1')
    return Path(name).read_text(encoding='latin1')

def parse(text, split_uncertain):
    pages = defaultdict(list)
    for line in text.splitlines():
        heading = re.match(r'^<(f[^. >]+)>.*?\$I=(\w)', line)
        if heading:
            section = heading[2]
            continue
        row = re.match(r'^<(f[^.]+)\.(\d+),.(\w\w)>\s*(.*)', line)
        if not row:
            continue
        f, number, kind, value = row.groups()
        value = re.sub(r'<![^>]*>|<%>|<\$>', '', value)
        value = value.replace('<->', '.').replace(',', '.' if split_uncertain else '')
        words = tuple(x for x in value.split('.') if x)
        pages[f].append((section, int(number), kind, words))
    return pages

def repeats(pages):
    found = defaultdict(list)
    for f, lines in pages.items():
        for _, n, kind, words in lines:
            for j, word in enumerate(words):
                for size in (1, 2):
                    phrase = ' '.join(words[j:j+size])
                    if j+size <= len(words) and phrase in (
                            'doldam', 'dol dam', 'otolor', 'shedy qotol'):
                        found[phrase].append(f'{f}.{n} (position {j+1})')
    return dict(found)

def moon_labels(pages):
    # Compare complete labels. Preserve uncertain readings as printed.
    moons = [t for _,n,k,t in pages['f67r2'] if k == 'Ls']
    bath = [(f,n,t) for f, lines in pages.items() for s,n,k,t in lines
            if s == 'B' and k.startswith('L')]
    print('Moon labels',len(moons),'pool and pipe labels including figures',len(bath),
          'shared',[(f,n,t) for f,n,t in bath if t and t in moons])

    # A descriptive comparison pool. This is not a calibrated significance test.
    sky = [(f,n,t) for f, lines in pages.items() for s,n,k,t in lines
           if s == 'A' and k == 'Ls']
    hits = [(f,n,t) for f,n,t in sky if t in {b[2] for b in bath}]
    chance = 1 - comb(len(sky)-len(hits),len(moons)) / comb(len(sky),len(moons))
    print('Astronomical Ls records',len(sky),'with bath matches',hits)
    print('Fraction of equally sized subsets with any match',round(chance,4))

def matches(pages):
    # A paragraph block is an uninterrupted run of P records.
    # Each candidate is a one-group, plain lower-case Lf record from the
    # immediately preceding run of labels. Keep whole records, including duplicates.
    total, actual, blocks, dist = 0, 0, 0, Counter({0:1})
    for f, lines in pages.items():
        if lines[0][0] != 'P':
            continue
        pairs = []
        pending = []
        for category, items in groupby(lines, lambda line:line[2][0]):
            if category == 'L':
                pending = [(n,t[0]) for _,n,k,t in items
                           if k == 'Lf' and len(t)==1 and re.fullmatch('[a-z]+',t[0])]
            else:
                if category == 'P' and pending:
                    words = {w for _,n,k,t in items for w in t}
                    pairs.append((pending, words))
                pending = []
        m = len(pairs)
        if m < 2:
            continue
        blocks += m
        total += sum(len(labels) for labels, _ in pairs)
        scores = [[sum(w in target for n,w in labels) for _,target in pairs]
                  for labels,_ in pairs]
        actual += sum(scores[i][i] for i in range(m))
        print(f, 'labels', sum(len(x) for x,_ in pairs), 'blocks', m,
              'matches', [(n,w) for labels,words in pairs for n,w in labels if w in words])
        # Count all permutations within this page, then combine pages exactly.
        local = Counter(sum(scores[i][p[i]] for i in range(m))
                        for p in permutations(range(m)))
        combined = Counter()
        for a,b in dist.items():
            for x,y in local.items():
                combined[a+x] += b*y
        dist = combined
    n = sum(dist.values())
    print('Labels', total, 'blocks', blocks, 'observed', actual,
          'mean across all assignments', round(sum(x*y for x,y in dist.items())/n,3))
    print('All assignments', n, 'fraction with at least as many matches',
          round(sum(y for x,y in dist.items() if x>=actual)/n,3))

if __name__ == '__main__':
    for name in sys.argv[1:] or [BASE+f for f in EDITIONS]:
        text = read_text(name)
        for split in (True, False):
            print(name, 'split uncertain spaces' if split else 'join uncertain spaces')
            pages = parse(text, split)
            print(repeats(pages))
            moon_labels(pages)
            matches(pages)
