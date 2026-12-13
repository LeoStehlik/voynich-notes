# Reading the Voynich manuscript

What could a reader have looked up in [Yale, Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046)? These are exploratory tests. No word here has an established translation. Latin letters in code style stand for marks in a modern transcription. They do not assign sounds to the script.

## Field notes

1. [The blue root and the red moon](notes/01-blue-root.md) follows two photographs, f99v and f77v, into the adjoining pages.
2. [The two bulls](notes/02-two-bulls.md) asks what an ancient text can leave behind in a later copy. It follows a rare word across the zodiac foldout and tests apparent keys against shuffled signs.
3. [Could the script record Chinese sounds?](notes/03-sounds.md) tests two historical homophones, a Sanskrit false key and the effect of moving word boundaries.

## Repeat the checks

Python 3.9 or later and its standard library are enough. From the repository root run

```sh
python3 scripts/voynich_check.py
python3 scripts/zodiac.py
python3 scripts/dials.py
```

These scripts read [public transcriptions](https://www.voynich.nu/transcr.html) over HTTPS. They also take local inputs as described in each file. A disagreement between transcriptions describes uncertainty about the same marks on one manuscript. The two readings are not independent sets of evidence.

The English labels for manuscript sections follow the illustrations. Historical material is discussed as evidence about books and their readers. A comparison with a calendar or medical text establishes a possible form for a book. A claim of common ancestry would require further evidence.
