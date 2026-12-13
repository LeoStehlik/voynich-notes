"""Small IVTFF reader for the named editions. No linguistic values are assumed."""

import argparse
import csv
import hashlib
import io
import re
import urllib.request
from collections import defaultdict
from pathlib import Path

MENGGU = "9e4bc2d2f80e919929238a70c07f4dd730d86a6f"
CBETA = "7a838f655fbcc8232caccf9c155857e658452779"
BASE = "https://www.voynich.nu/data/"
ZL, IT, RF = "ZL3b-n.txt", "IT2a-n.txt", "RF1b-er.txt"
INPUTS = {
    ZL: (BASE + ZL, "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    IT: (BASE + IT, "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
    RF: (BASE + RF, "eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2"),
    "data.tsv": (
        f"https://raw.githubusercontent.com/nk2028/menggu-ziyun-data/{MENGGU}/data.tsv",
        "ecd0e014d597b67212186c3e84ec6732ece52c035be80f3c47b314fe3415aa65",
    ),
    "T21n1299.xml": (
        f"https://raw.githubusercontent.com/cbeta-org/xml-p5/{CBETA}/T/T21/T21n1299.xml",
        "3b662e778076f6a73b2f6cdd2e3a358e07c99aa55afae342c06ab19d7b92f93a",
    ),
}
zps = "f70v2 f70v1 f71r f71v f72r1 f72r2 f72r3 f72v3 f72v2 f72v1 f73r f73v".split()
labels = "Pisces Aries Aries Taurus Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius".split()
zones = list(dict.fromkeys(labels))


def read_inputs(names):
    parser = argparse.ArgumentParser(
        description="Read verified public data. Output goes to stdout."
    )
    parser.add_argument(
        "--data",
        type=Path,
        help="directory of input files, as named in data408.INPUTS. Without this option, download to memory.",
    )
    folder = parser.parse_args().data
    result = {}
    for name in names:
        url, sha = INPUTS[name]
        if folder:
            raw = (folder / name).read_bytes()
        else:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Beinecke-MS408-research/1.0"}
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read()
        if hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError(
                f"{name} has changed or is incomplete. Check the source before comparing results."
            )
        if name == "data.tsv":
            result[name] = list(
                csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="\t")
            )
        else:
            result[name] = raw.decode("utf-8" if name.endswith(".xml") else "latin1")
    return result


def read(text, split=False):
    """Retain statement boundaries, kind and explicit start-of-paragraph marker.
    The usual run joins uncertain spaces (commas). Angle-bracket interruptions
    separate words. Reject ambiguous forms downstream, keeping slot positions.
    """
    pages = defaultdict(list)
    fields = {}
    for line in text.splitlines():
        heading = re.match(r"^<(f[^. >]+)>.*", line)
        if heading:
            fields[heading[1]] = dict(re.findall(r"\$(\w+)=([^ >]+)", line))
        row = re.match(r"^<(f[^.]+)\.(\d+),.(\w\w)>\s*(.*)", line)
        if not row:
            continue
        f, n, k, t = row.groups()
        norm = re.sub(r"<![^>]*>|<%>|<\$>", "", t)
        words = tuple(
            w
            for w in norm.replace("<->", ".")
            .replace(",", "." if split else "")
            .split(".")
            if w
        )
        pages[f].append((int(n), k, words, "<%>" in t))
    return pages, fields


def plain(w):
    return bool(re.fullmatch("[a-z]+", w))


def compatible(a, b, tol):
    """Equality or Levenshtein distance at most one."""
    if a == b:
        return True
    if tol == 0 or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    s, longer = sorted([a, b], key=len)
    return any(longer[:i] + longer[i + 1 :] == s for i in range(len(longer)))


def short(w):
    """A sensitivity test for common sequences of EVA letters."""
    return re.sub(
        "c[kfpt]h|[cs]h", lambda m: m[0][1 if len(m[0]) == 3 else 0].upper(), w
    )
