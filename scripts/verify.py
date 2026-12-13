"""Reproduce the saved Voynich checks. With --data DIR no network is used."""

import argparse
import difflib
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import urllib.request

from containers import GC
from data408 import BASE, INPUTS, ZL, IT

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
RESULTS = ROOT / "results"
SOURCES = {
    **INPUTS,
    "RF1b-e.txt": (
        BASE + "RF1b-e.txt",
        "e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782",
    ),
}


def collect(folder, cache):
    assert GC in SOURCES
    for name, (url, checksum) in SOURCES.items():
        dest = cache / name
        if folder:
            original = folder / name
            if not original.is_file():
                raise SystemExit("Missing source file " + str(original))
            shutil.copyfile(original, dest)
        else:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Beinecke-MS408-research/1.0"}
            )
            with urllib.request.urlopen(req, timeout=100) as fp, dest.open("wb") as out:
                shutil.copyfileobj(fp, out)
        actual = hashlib.sha256(dest.read_bytes()).hexdigest()
        if actual != checksum:
            raise SystemExit(
                f"Unexpected SHA-256 for {name}. Expected {checksum}, got {actual}. Check the public edition."
            )
        print("Source verified", name, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data", type=Path, help="directory of seven previously downloaded input files"
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--image", type=Path, help="also run the optional ink test with a local JPEG"
    )
    group.add_argument(
        "--with-ink",
        action="store_true",
        help="also retrieve the Yale scan and run the ink test",
    )
    parser.add_argument(
        "--with-moons",
        action="store_true",
        help="also measure both bundled JPEGs using NumPy and Pillow",
    )
    opts = parser.parse_args()
    if opts.data and opts.with_ink:
        parser.error(
            "For offline operation, use --image with the JPEG in place of --with-ink."
        )
    # The first three scripts use positional arguments. Use bare input names
    # to keep their stdout independent of the location of the working copy.
    jobs = [
        ("voynich_check", [ZL, IT], "voynich_check"),
        ("zodiac", ["."], "zodiac"),
        ("dials", [ZL, IT], "dials"),
    ]
    for name, text in [
        ("calendar_test", "calendar"),
        ("reference_book", "reference"),
        ("sounds", "sounds"),
        ("units", "units"),
        ("interruptions", "interruptions"),
        ("tag_check", "tag-check"),
        ("known_sounds", "known-sounds"),
        ("sectors", "sectors"),
        ("containers", "containers"),
        ("paragraphs", "paragraphs"),
        ("spokes", "spokes"),
        ("shoulders", "shoulders"),
        ("crescent", "crescent"),
        ("star_pairs", "star-pairs"),
        ("trail", "trail"),
        ("echoes", "echoes"),
        ("order", "order"),
        ("cues", "cues"),
        ("roles", "roles"),
        ("finder", "finder"),
        ("closings", "closings"),
        ("transfer", "transfer"),
    ]:
        jobs.append((name, ["--data", "."], text))
    for name in ("handbook", "stanza"):
        jobs.append((name, [], name))
    if opts.image or opts.with_ink:
        jobs.append(
            ("ink", ["--image", str(opts.image.resolve())] if opts.image else [], "ink")
        )
    if opts.with_moons:
        jobs.append(("moon_colour", [], "moon-colour"))
    assert {out for _, _, out in jobs} | {"ink", "moon-colour"} == {
        p.stem for p in RESULTS.glob("*.txt")
    }
    env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
    failures = []
    with tempfile.TemporaryDirectory(prefix="voynich-check-") as name:
        work = Path(name)
        collect(opts.data, work)
        for script, args, report in jobs:
            process = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / (script + ".py"))] + args,
                env=env,
                cwd=work,
                capture_output=True,
                encoding="utf-8",
            )
            reference = (RESULTS / (report + ".txt")).read_text(encoding="utf-8")
            if process.returncode or process.stdout != reference:
                print("Discrepancy", script, "exit", process.returncode, flush=True)
                if process.stderr:
                    print(process.stderr[-1100:])
                if not process.returncode:
                    diff = difflib.unified_diff(
                        reference.splitlines(),
                        process.stdout.splitlines(),
                        fromfile="stored",
                        tofile="run",
                        lineterm="",
                        n=0,
                    )
                    for i, line in enumerate(diff):
                        if i == 12:
                            break
                        print(line[:200])
                failures.append(script)
            else:
                print("Matches", report, flush=True)
    if failures:
        raise SystemExit("Review " + ", ".join(failures))
    print(len(jobs), "reports match the saved results.")


if __name__ == "__main__":
    main()
