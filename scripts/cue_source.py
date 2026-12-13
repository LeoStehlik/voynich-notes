"""Build the derived comparison table for note 23 from public research files.
The table contains short cues and counts. Usage: python3 scripts/cue_source.py --sources DIR
to audit local copies, or --fetch for the original URLs. Output goes to stdout.
Checksums protect against subsequent editorial changes.
"""

from pathlib import Path
from collections import Counter
import argparse, csv, hashlib, re, sys, urllib.request

BASE = "https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/work/Notes/077/"
FILES = {
    "Feb": (
        "by-hand/bencao-fu-chu-clean.ivp",
        "5033000a10ec07421702ca2464ac24dfd0c6c047824dbbda64d327299b54826a",
    ),
    "Sep": (
        "bencao/res/bencao-fu-ch-par.ivt",
        "33dd0097590f2b6adeb3fc86cb3ee54c4356cadd0b62479933f95119e3a5d931",
    ),
    "SPS": (
        "res/starps-fu-ec-par.ivt",
        "13ea3b3a986b88b4f78b6447497d513710c00848e02ce94599de9a888a768474",
    ),
}
SAMPLE = {"Feb": "b1.4.096", "Sep": "b1.4.096", "SPS": "f105v.32"}
CODES = {
    "Feb": ("主", "主治", "味"),
    "Sep": ("主", "主治", "味"),
    "SPS": ("daiin", "daiin|dair|laiin", "[pf]"),
}
TABLE = Path(__file__).resolve().parents[1] / "results" / "cues.csv"


LINE_FILE = (
    "res/starps-fu-ec-lin.ivt",
    "3a385cded5fa21f60422ddf871d8d36f5c159b38907bf4ea5be64541ce20a572",
)
SPELLINGS = ("daiin", "dair", "laiin", "kaiin", "dain")


def verified(name, checksum, folder):
    if folder:
        raw = (folder / Path(name).name).read_bytes()
    else:
        req = urllib.request.Request(
            BASE + name, headers={"User-Agent": "Beinecke-MS408-research/1.0"}
        )
        with urllib.request.urlopen(req, timeout=160) as r:
            raw = r.read()
    assert hashlib.sha256(raw).hexdigest() == checksum, "File changed: " + name
    return raw.decode("utf-8").splitlines()


def get(src, folder):
    rows = []
    for line in verified(*FILES[src], folder):
        if line.startswith("<"):
            k, w = line.split()
            if src == "SPS":
                assert re.fullmatch("[a-z?]+", w)
            else:
                w = "".join(c for c in w if c.isalpha())
                assert w.startswith("丹雄鸡") == (k[1:-1] == SAMPLE[src])
            rows.append((k[1:-1], w))
    assert (
        len(set(k for k, w in rows))
        == len(rows)
        == {"Feb": 359, "Sep": 366, "SPS": 330}[src]
    )
    return rows


def dates(words, width):
    """For every literal pattern of one width, number of paragraphs in
    which it occurs only once, beginning in the first quarter. Look at
    every offset, so overlapping copies disqualify one another too."""
    out = Counter()
    for w in words:
        seq = [w[i : i + width] for i in range(len(w) - width + 1)]
        numbers = Counter(seq)
        for t in seq[: (len(w) + 3) // 4]:
            if numbers[t] == 1 and "?" not in t:
                out[t] += 1
    return out


def winners(entries, maxwidth):
    cut = len(entries) // 2
    for width in range(1, maxwidth + 1):
        a, b = (dates(part, width) for part in (entries[:cut], entries[cut:]))
        pick = min(a, key=lambda t: (-a[t], t))
        yield pick, a[pick], cut, b[pick], len(entries) - cut


def offsets(pat, w):
    return [m.start() for m in re.finditer(pat, w)]


def score(w, pat):
    i = w.find(pat)
    return int(i >= 0 and 4 * i < len(w) and w.find(pat, i + 1) < 0)


def split_lines(folder, entries):
    """Check that the line file and the passage file are identical streams.
    This also checks that no proposed cue is lost at a passage boundary."""
    sizes = {}
    trans = {}
    for line in verified(*LINE_FILE, folder):
        if line.startswith("<"):
            k, w = line.split()
            k = k[1:-1]
            if k in entries:
                current = k
                sizes[k] = []
                trans[k] = ""
            w = w.replace("<%>", "").replace("<$>", "")
            assert w and entries[current].startswith(trans[current] + w)
            sizes[current].append(len(w))
            trans[current] += w
    assert trans == entries
    joined = "".join(entries.values())
    for s in SPELLINGS:
        assert joined.count(s) == sum(w.count(s) for w in entries.values())
    return sizes


def derive(sources, writer, sizes):
    writer.writerow(
        [
            "source",
            "location",
            "length",
            "cue1",
            "cue2",
            "cue3",
            "selection",
            "early_unique",
            "next",
            "after",
            "line_lengths",
            "forms",
        ]
    )
    for src, rows in sources.items():
        others = [w for k, w in rows if k != SAMPLE[src]]
        keys = [t[0] for t in winners(others, 8 if src == "SPS" else 3)]
        for j, (k, w) in enumerate(rows):
            extra = ["", ""]
            if src == "Feb" and "味" in w:
                extra = list(w[w.index("味") + 1 : w.index("味") + 3])
                assert len(extra) == 2
            writer.writerow(
                [
                    src,
                    k,
                    len(w),
                    *(" ".join(map(str, offsets(pat, w))) for pat in CODES[src]),
                    " ".join(keys) if j == 0 else "",
                    "".join(str(score(w, z)) for z in keys),
                    *extra,
                    " ".join(map(str, sizes[k])) if src == "SPS" else "",
                    (
                        " ".join(
                            str(match.start())
                            + "."
                            + str(SPELLINGS.index(match.group()))
                            for match in re.finditer("|".join(SPELLINGS), w)
                        )
                        if src == "SPS"
                        else ""
                    ),
                ]
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--sources", type=Path)
    group.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    sources = {src: get(src, args.sources) for src in FILES}
    derive(
        sources,
        csv.writer(sys.stdout, lineterminator="\n"),
        split_lines(args.sources, dict(sources["SPS"])),
    )


if __name__ == "__main__":
    main()
