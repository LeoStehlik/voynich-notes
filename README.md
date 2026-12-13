# Reading the Voynich manuscript

What could a reader have looked up in [Yale, Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046)? These are exploratory tests. No word here has an established translation. Latin letters in code style stand for marks in a modern transcription. They do not assign sounds to the script.

## Field notes

1. [The blue root and the red moon](notes/01-blue-root.md) follows two photographs, f99v and f77v, into the adjoining pages.
2. [The two bulls](notes/02-two-bulls.md) asks what an ancient text can leave behind in a later copy. It follows a rare word across the zodiac foldout and tests apparent keys against shuffled signs.
3. [Could the script record Chinese sounds?](notes/03-sounds.md) tests two historical homophones, a Sanskrit false key and the effect of moving word boundaries.
4. [A late copy of an earlier world](notes/04-copy.md) compares calendars, Indian half-signs and older traditions in later witnesses.
5. [How would someone use this book?](notes/05-reference.md) follows the two photographed pages into possible indexes and other illustrations.
6. [What if the spaces are misleading?](notes/06-pieces.md) bounds the number of reusable units and compares genuine spellings with recombined strings.

## Repeat the checks

Python 3.9 or later and its standard library are enough. From the repository root run

```sh
python3 scripts/voynich_check.py
python3 scripts/zodiac.py
python3 scripts/dials.py
python3 scripts/calendar_test.py
python3 scripts/reference_book.py
python3 scripts/sounds.py
python3 scripts/units.py
```

These scripts read [public transcriptions](https://www.voynich.nu/transcr.html) over HTTPS. They also take local inputs as described in each file. A disagreement between transcriptions describes uncertainty about the same marks on one manuscript. The two readings are not independent sets of evidence.

The English labels for manuscript sections follow the illustrations. Historical material is discussed as evidence about books and their readers. A comparison with a calendar or medical text establishes a possible form for a book. A claim of common ancestry would require further evidence.

## The sound tests

Run `python3 scripts/sounds.py` from the repository root. Compare the output with [the saved run](results/sounds.txt). Centuries of scribal variation could change the result of a sound comparison. The script tests particular spellings under stated assumptions.

* [data408.py](scripts/data408.py) records file URLs and SHA-256 digests. For an offline rerun, place the five files under the exact input filenames in one directory and supply `--data path/to/directory`. A changed file triggers an error. For the two versioned sources, use the indicated commits. No third-party corpus is included in this repository.
* Transcription codes ZL, IT and RF refer to the specific releases in the [catalogue](https://www.voynich.nu/transcr.html). The main comparison joins uncertain spaces within words. The second inventory run separates them. Matched counts take the minimum number of occurrences of each lowercase form on the same panel, numbered record and record type in both IT and ZL. A record may contain more than one word. An identical record means identical normalized token sequences, after removal of comments and structural markers.
* To illustrate spacing, we remove electronic note, reading and table-of-contents tags with their contents from the body of [CBETA T1299](https://github.com/cbeta-org/xml-p5/blob/7a838f655fbcc8232caccf9c155857e658452779/T/T21/T21n1299.xml). We ignore whitespace and use runs in U+3400 through U+9FFF. Characters absent from the [dictionary dataset](https://github.com/nk2028/menggu-ziyun-data) break a run. At each character we take the first listed reading in the headword or variant fields. This deliberately crude conversion tests spacing with fixed input and fixed readings. It is not a historical reconstruction.
* On f69v join all parts of an inward radial record in transcription order. Try all 28 offsets in both directions. The equality test allows the alternatives in square brackets. The affinity scores for the Sanskrit and Persian lists leave the ambiguous slots unscored. For each of 10,000 random orders (seed 1419), repeat the whole 56-placement search. Frequencies are descriptive. No search here corrects for all possible source traditions.
* For [Yano’s Sanskrit sequence, p. 66](https://www.cc.kyoto-su.ac.jp/~yanom/pdf/yano_papers/Yano_2017_JIT.pdf#page=2) compare 9–10, 18–19, 24–25. The second sequence uses [Chandra’s ordering, p. 162](https://sanskrit.nic.in/SVimarsha/V3/c14.pdf#page=9), with the last pair at 27–28. Both start at Kṛttikā. Sum the lengths of the common prefixes of the three first names and the three second names, and the lengths of the shared endings of each adjacent pair. The Persian score adds the prefix shared by [names 22–25](https://ismi.mpiwg-berlin.mpg.de/static/resources/Muiniyya_2020_vol2/010-Muiniyya-vol2-book-2-ch3_EN.pdf#page=8) to that for 26–27.
* On the zodiac, Skt uses one transliteration unit per letter, keeping aspirates together. MZY uses one code point per ’Phags-pa sign, plus the spelling for 宮 in each name. For Scorpio we substitute 蠍 for the absent 蝎. SktAlt permits extra forms and MZYshort drops 宮. These are sensitivity tests. Each uses both literal EVA and a variant with ch, sh and the four c…h gallows forms grouped. Key assignments must be one-to-one. The script first verifies it can recover all ten matches in artificial data with a known key.

## The segmentation experiment

[units.py](scripts/units.py) uses a disjoint-set lower bound and constructs candidate inventories for a two-piece and three-piece model. The [two-piece certificate](results/two-piece-proof.csv) indexes the sorted list of distinct matched forms, using zero-based indices for both words and letters. The verifier checks all possible cuts, including no cut. Use Python without optimization. The results are deterministic for the specified input versions.

For the three-piece search, rank observed substrings of one to five letters by counts over distinct training types, with overlaps. Prefer those seen at least 90 times and every individual letter. Visit the longest training forms first, in alphabetical order within lengths. Minimize new pieces, then inverse-frequency cost of new pieces, number of pieces, maximum length and lexical order. The returned inventory contains only the pieces used. Other thresholds are reported as sensitivity checks. Each shuffled sample preserves the number of records of each length. At column i draw the next letter without replacement from the pool of original strings with the same preceding k letters at the same position. An assertion verifies the first shuffle in each run. Each comparison uses 200 shuffles with seed 69485. Recombined sequences can repeat. The two withheld gatherings are Q13 and Q19 (IVTFF M and S). Q20 (T) is a second diagnostic.
