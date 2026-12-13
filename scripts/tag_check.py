"""Re-run the main spacing experiment allowing vertically offset gaps
and removing inline scribal tags before parsing words. See notebook 07.
"""

from pathlib import Path
import re
from data408 import ZL, IT, read_inputs
from units import inventories, bounds, verify, triple, detail


def main():
    if not __debug__:
        raise SystemExit("Run without -O so the certificate is checked.")
    data = read_inputs([ZL, IT])
    work = {}
    for name, t in data.items():
        note = r"<@[^>]+>"
        print(
            name,
            "uneven interruptions",
            t.count("<~>"),
            "inline metadata",
            len(re.findall(note, t)),
        )
        work[name] = re.sub(note, "", t.replace("<~>", "<->"))
    old = inventories(data)[0]["agreed"]
    a, bypanel, m = inventories(work)
    b, _, _ = inventories(work, True)
    inv = a["agreed"]
    assert set(old) <= set(inv)
    print("Previously excluded forms in matching records", sorted(set(inv) - set(old)))
    path = Path(__file__).resolve().parents[1] / "results" / "two-piece-proof.csv"
    index = sorted(old)
    refs = [tuple(map(int, t.split(","))) for t in path.read_text().splitlines()[1:]]
    cert = [(index[i], j) for i, j in refs]
    print("Old certificate tested on expanded forms", verify(inv, cert))
    for title, sub in [("join", a), ("split", b)]:
        for key, sel in sub.items():
            bounds(title + " " + key, sel)
    for cap in (14, 5):
        used, parts, _ = triple(inv, 90, cap)
        print("Three pieces, maximum length", cap, "inventory", len(used))
    print("held out quire codes MS")
    detail(bypanel, lambda f: m[f]["Q"] in "MS")


if __name__ == "__main__":
    main()
