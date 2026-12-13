"""Reproduce the two-bulls investigation with Python 3.9+ (standard library).
Run python3 zodiac.py with no arguments to download the five public versions
in memory, or give the directory containing the named IVTFF files. Does not
write anything. See also dials.py for the separate position tests.

Reference: https://www.voynich.nu/transcr.html
Location: https://collections.library.yale.edu/catalog/2002046?child_oid=1006203
Treat tokens as transcribed strings, without presumed sound values.
"""
from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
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

PANELS = 'f70v2 f70v1 f71r f71v f72r1 f72r2 f72r3 f72v3 f72v2 f72v1 f73r f73v'.split()
HALVES = PANELS[1:5]
SPLIT = [tuple(HALVES[:2]), tuple(HALVES[2:])]
GROUPS = [[PANELS[0]], *SPLIT, *[[f] for f in PANELS[5:]]]
# Separate hypotheses. Bracketed letters in the historical readings have
# either been expanded or omitted. We allow all prescribed alternatives.
HYPOTHESES = {
    'Signs': 'pisces aries taurus gemini cancer leo virgo libra scorpio/scorpius sagittarius',
    'Latin months': 'martius aprilis maius iunius iulius augustus september october november december',
    'Month notes': 'mars aberil may jong iollet augst septeb/septemb/septebr/septembr octebre/octembre novebre/novembre decebre',
}
def plain(token):
    return re.fullmatch('[a-z]+', token) is not None

def plain_label(t):
    return t and all(plain(w) for w in t)

def locations(d):
    result = defaultdict(list)
    for f, lines in d.items():
        band = 0
        for sec, n, k, row in lines:
            band += (k == 'Cc')
            for pos, w in enumerate(row, 1):
                result[w].append((f, band if k=='Cc' else 0, n, pos))
    return result

def compare(d):
    occ = locations(d)
    for w in ('okeodaly','okeo@152;aly','ohco8ae9','ohco7ae9','otolor'):
        if w in occ:
            print('  ',w, 'panel, ring (0=other), record, position', occ[w])
    # Full manuscript, two occurrences in distinct zodiac panels, in circular text.
    pairs = [(w,f,g,i,j) for w,locs in occ.items() if plain(w) and len(locs)==2
             for (f,i,_,_), (g,j,_,_) in [locs]
             if f!=g and f in PANELS and g in PANELS and i and j]
    print('  Across two wheels in circular text, exactly twice in manuscript:', pairs)
    rings = {f:{w for _,_,k,t in d[f] if k=='Cc' for w in t if plain(w)} for f in PANELS}
    labs = {f:[t for _,_,k,t in d[f] if k=='Lz' and plain_label(t)] for f in PANELS}
    totals = Counter(t for group in GROUPS for t in set().union(*(labs[f] for f in group)))
    print('  Readable labels',sum(map(len,labs.values())), 'types',len(totals),
          'distinct sign count -> types',dict(sorted(Counter(totals.values()).items())))
    scores = {}
    for f,g in combinations(PANELS,2):
        a,b = rings[f],rings[g]
        scores[f,g] = len(a&b) / len(a|b)
    for f,g in SPLIT:
        r = scores[f,g]
        print('  Pair',f,g,'common labels', sorted(set(labs[f])&set(labs[g])),
              'band words shared / union',len(rings[f]&rings[g]),len(rings[f]|rings[g]),
              'Jaccard',round(r,4),'rank',1+sum(x>r for x in scores.values()),
              'of',len(scores),'shared',sorted(rings[f]&rings[g]))
    # No wrap-around, no partial labels. Repeated labels score once per occurrence.
    for_halves = [HALVES,[f for f in PANELS if f not in HALVES]]
    hist = Counter({0:1})
    observed = 0
    for fs in for_halves:
        bands = {g:[t for _,_,k,t in d[g] if k=='Cc'] for g in fs}
        def hits(f,g):
            return sum(any(t==row[i:i+len(t)] for row in bands[g] for i in range(len(row)))
                       for t in labs[f])
        scores = {(f,g):hits(f,g) for f in fs for g in fs}
        observed += sum(scores[f,f] for f in fs)
        sub = Counter(sum(scores[f,g] for f,g in zip(fs,p)) for p in permutations(fs))
        new = Counter()
        for a,b in hist.items():
            for i,j in sub.items():
                new[a+i] += b*j
        hist = new
    n = sum(hist.values())
    print('  Labels echoed by own bands',observed,'permutations',n,
          'mean',round(sum(i*j for i,j in hist.items())/n,3),
          'fraction >= observed',round(sum(j for i,j in hist.items() if i>=observed)/n,4))

def variant(d):
    # Count distinct non-zodiac strings that occur exactly twice outside
    # the zodiac after folding just the two shapes. Require one such glyph.
    words = defaultdict(Counter)
    for f, lines in d.items():
        for sec,n,k,t in lines:
            if sec=='Z':
                continue
            for w in t:
                folded = w.replace('@152;', 'd')
                if plain(folded) and folded.count('d')==1:
                    words[folded][w]+=1
    doubles = [c for c in words.values() if sum(c.values())==2]
    print('  Outside zodiac, one d, otherwise plain after folding, seen twice:',
          len(doubles),'different shapes',sum(len(c)==2 for c in doubles))

def compress(word):
    # Treat a handful of common EVA multigraphs as single units. This is
    # a sensitivity check, not a reconstruction of the original alphabet.
    return re.sub('c[kfpt]h|[cs]h',lambda m:m[0][1 if len(m[0])==3 else 0].upper(),word)

def extend(key,name,cipher):
    if len(name)!=len(cipher):
        return None
    result = key.copy()
    for a,b in zip(name,cipher):
        if result.setdefault(a,b)!=b:
            return None
    return result if len(set(result.values()))==len(result) else None

def keys(d):
    # Generous search: any individual clean token anywhere within a panel,
    # even inside a multi-token label. Identical reading required on both halves.
    words = {f:{w for _,_,k,t in d[f] if k in ('Cc','Lz') for w in t if plain(w)}
             for f in PANELS}
    for combine in (False,True):
        vocab = [set.intersection(*[{compress(w) if combine else w for w in words[f]}
                                    for f in group]) for group in GROUPS]
        for kind,names in HYPOTHESES.items():
            choices = [[(n,w) for n in variants.split('/') for w in sorted(v)
                        if extend({},n,w) is not None]
                       for variants,v in zip(names.split(),vocab)]
            # Best partial solution, allowing skipped panels. Search all one-to-one
            # mappings consistent over the chosen targets in this one hypothesis.
            def visit(i,key,chosen):
                if i==len(choices):
                    return chosen
                best = visit(i+1,key,chosen)
                for n,w in choices[i]:
                    trial = extend(key,n,w)
                    if trial is not None:
                        candidate = visit(i+1,trial,chosen+[(n,w)])
                        if len(candidate)>len(best):
                            best = candidate
                return best
            solution = visit(0,{},[])
            print('  ',kind,'grouped' if combine else 'literal',
                  'individual fits',list(map(len,choices)),'best compatible',
                  len(solution),'one example',solution)

def rate(words):
    return sum(w.startswith('o') for w in words)

def contrast(d):
    # Retain clean first tokens of labels. Match with all clean words of
    # neighboring prose or circular writing on the same panel, not other labels.
    for sel in ('Z','P','B','f99v','f77v'):
        pages = [f for f,l in d.items() if (l[0][0]==sel if len(sel)==1 else f==sel)]
        positive = matched = successes = panel_count = 0
        expected = 0.0
        pre, body, lines = [], [], []
        for f in pages:
            a = [t[0] for _,_,k,t in d[f] if k.startswith('L') and t and plain(t[0])]
            b = [w for _,_,k,t in d[f] if k[0] in 'PC' for w in t if plain(w)]
            c = [t[0] for _,_,k,t in d[f] if k[0] in 'PC' and t and plain(t[0])]
            pre.extend(a)
            body.extend(b)
            lines.extend(c)
            if a and b:
                panel_count += 1
                positive += rate(a)*len(b)>rate(b)*len(a)
            # Direct standardization by page and token length in EVA characters.
            for w in a:
                peers = [p for p in b if len(p)==len(w)]
                if peers:
                    matched += 1
                    successes += w.startswith('o')
                    expected += rate(peers)/len(peers)
        print('  Initial o',sel,'label starts, text tokens, text starts',
              [(rate(v),len(v)) for v in (pre,body,lines)],
              'positive panels',positive,'/',panel_count,'same-length on same panel',
              successes,'/',matched,'vs expected',round(expected,2))
        retained = [[w for w in v if not w.startswith(('ot','ok'))] for v in (pre,body)]
        print('  After removing ot and ok',sel,'label starts vs running text',
              [(rate(v),len(v)) for v in retained])


def shuffletest(d,kind):
    names=HYPOTHESES[kind].split()
    words = {f:{w for _,_,k,t in d[f] if k in ('Cc','Lz') for w in t if plain(w)}
             for f in PANELS}
    vocab=[sorted(set.intersection(*(words[f] for f in group))) for group in GROUPS]
    # The two paired signs stay fixed. Move the other eight entries.
    free=[0,*range(3,10)]
    choices={}
    for i,variants in enumerate(names):
        for j,v in enumerate(vocab):
            choices[i,j]=[(n,w) for n in variants.split('/') for w in v if extend({},n,w)!=None]
    threshold = 3 if kind=='Month notes' else 2
    from functools import lru_cache
    @lru_cache(None)
    def can(indices):
        def visit(steps,key):
            if not steps:
                return True
            for n,w in choices[steps[0]]:
                trial=extend(key,n,w)
                if trial is not None and visit(steps[1:],trial):
                    return True
            return False
        return visit(sorted(indices,key=lambda x:len(choices[x])),{})
    good=total=0
    for p in permutations(free):
        arrangement = [(i,j) for i,j in enumerate([p[0],1,2,*p[1:]]) if choices[i,j]]
        good += any(can(selection) for selection in combinations(arrangement,threshold))
        total += 1
    print(kind, 'shuffles fitting at least',threshold,'anchors',good,total,good/total)


def openings(d):
    # The transcription, not necessarily the scribe, defines where a ring starts.
    for z in (True,False):
        rings=[t for f,lines in d.items() for s,n,k,t in lines if k=='Cc'
               and (s=='Z')==z and t]
        first=[t[0] for t in rings if plain(t[0])]
        last=[t[-1] for t in rings if plain(t[-1])]
        other=[w for t in rings for w in t[1:] if plain(w)]
        print('  Circles', 'zodiac' if z else 'elsewhere', 'first, last, after first',
              [(rate(v),len(v)) for v in (first,last,other)])
    for section in ('Z','P','B'):
        labels = [t[0] for f,lines in d.items() for s,n,k,t in lines if s==section
                  and k.startswith('L') and len(t)==1 and plain(t[0])]
        text = [w for f,lines in d.items() for s,n,k,t in lines if s==section
                and k[0] in 'PC' for w in t if plain(w)]
        def initial(v):
            return Counter(w[0] for w in v)
        a,b = initial(labels),initial(text)
        diff = {c:a[c]/len(labels)-b[c]/len(text) for c in sorted(a.keys() | b.keys())}
        print('  Single word labels',section, 'largest excess',max(diff,key=diff.get),
              'initial o',rate(labels),'/',len(labels))
    occ=locations(d)
    for w in ('dar','daim','cheo'):
        print('  Trial',w,len(occ[w]),'tokens. In zodiac and two photographs:',
              [l for l in occ[w] if l[0] in PANELS+['f99v','f77v']])
    for pair in SPLIT:
        common = set.intersection(*[{w for _,_,k,t in d[f] for w in t if plain(w)}
                                    for f in pair])
        print('  All plain tokens shared, including words within labels',pair,sorted(common))
    for f,n in [('f70v2',32),('f72r2',6)]:
        print('  Check the March and June readings',f,n,
              [t for _,i,_,t in d[f] if i==n])


if __name__=='__main__':
    for name in EDITIONS+['RF1b-er.txt','RF1b-e.txt','GC2a-n.txt']:
        data = read_text(str(Path(sys.argv[1])/name) if len(sys.argv)>1 else BASE+name)
        for split in (False,True):
            print(name,'split' if split else 'join','uncertain spaces')
            pages = parse(data,split)
            assert all(f in pages for f in PANELS)
            if name in EDITIONS+['RF1b-er.txt']:
                compare(pages)
                if name in EDITIONS:
                    keys(pages)
                    contrast(pages)
                    openings(pages)
                    if name==EDITIONS[0] and not split:
                        for kind in ('Signs','Month notes'):
                            shuffletest(pages,kind)
            else:
                occ = locations(pages)
                for w in ('okeodaly','okeo@152;aly','ohco8ae9','ohco7ae9'):
                    if w in occ:
                        print('  ',w,occ[w])
                if name=='RF1b-e.txt':
                    variant(pages)
