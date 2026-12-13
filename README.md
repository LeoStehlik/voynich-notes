# Reading the Voynich manuscript

What could a reader have looked up in [Yale, Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046)? These are exploratory tests. No word here has an established translation. Latin letters in code style stand for marks in a modern transcription. They do not assign sounds to the script.

**[Read the illustrated guide](notes/Voynich-If-the-book-could-speak.pdf)** · 24 pages · [Open the research notebook in Wrenlore](https://kb.cuveebits.com/s/general/p/8IkGX32WrY)

The guide follows the two photographs through the book. Page 3 has a prediction you can check with a finger. Turn to pages 8 to 11 to try the jar count. On page 17 try a date from the life of a Japanese monk. Pages 18 to 20 test two astronomical wheels and a tempting key to the zodiac. Page 24 brings together two channels that disappear into the binding. For bookmarks and clickable sources, open the PDF in a reader.

## Field notes

1. [The blue root and the red moon](notes/01-blue-root.md) follows two photographs, f99v and f77v, into the adjoining pages.
2. [The two bulls](notes/02-two-bulls.md) asks what an ancient text can leave behind in a later copy. It follows a rare word across the zodiac foldout and tests apparent keys against shuffled signs.
3. [Could the script record Chinese sounds?](notes/03-sounds.md) tests two historical homophones, a Sanskrit false key and the effect of moving word boundaries.
4. [A late copy of an earlier world](notes/04-copy.md) compares calendars, Indian half-signs and older traditions in later witnesses.
5. [How would someone use this book?](notes/05-reference.md) follows the two photographed pages into possible indexes and other illustrations.
6. [What if the spaces are misleading?](notes/06-pieces.md) bounds the number of reusable units and compares genuine spellings with recombined strings.
7. [Where the pen stopped](notes/07-gap.md) tests whether the writing can locate a plant without the picture. It includes a correction for two special transcription markers.
8. [The day that survived a rewrite](notes/08-nectar.md) follows Ennin from a recorded date into two versions of an astronomical manual and tests whether we can recover known syllables.
9. [The mirror across the moons](notes/09-mirror.md) checks two possible planetary readings of folio 67r2 against the colours, the spacing and the later zodiac series.
10. [Do the jars mark entries?](notes/10-jars.md) counts the vessels and plant rows on sixteen panels and compares them with three readings of the paragraph divisions.
11. [Hide the jars and keep the writing](notes/11-openings.md) tests whether the writing can locate those divisions when the illustrations are hidden.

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
python3 scripts/interruptions.py
python3 scripts/tag_check.py
python3 scripts/known_sounds.py
python3 scripts/sectors.py
python3 scripts/containers.py
python3 scripts/paragraphs.py
```

These scripts read [public transcriptions](https://www.voynich.nu/transcr.html) over HTTPS. They also take local inputs as described in each file. A disagreement between transcriptions describes uncertainty about the same marks on one manuscript. Several readings of one book share much of their evidence.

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

## Predicting the position of an interruption

See [interruptions.py](scripts/interruptions.py) and the [complete output](results/interruptions.txt). On ordinary P0 lines, count both interruption codes, including vertically offset writing. Omit malformed gaps at either end. Set aside each gathering (the IVTFF Q field) and train on the rest. No image, physical measurement or folio identifier enters the scoring rule. The target is a mark in a modern transcription. Lines with a break and lines without one are never classified against one another.

For each eligible space take the fraction of the line before its midpoint in ten equal bins, using the number of EVA letters plus one per space. Count letters in the two adjacent groups, capping lengths at seven. These three measurements define the geometry estimate. The near model adds the last letter on the left and the first on the right. The far model adds the first on the left and the last on the right. For each feature value take (observed interruptions + 1)/(expected interruptions + 1), assuming a uniformly random site on each training line for the expectation. Multiply the ratios and normalize across all possible positions on that line. The scores are relative weights, without a claim of probability calibration.

Ties for first share the credit equally. The log score is the average base-two logarithm of the normalized weight given to the correct site divided by its uniform weight. The comparison includes several exploratory models and filters. The columns vary both transcription and the set of eligible lines. An exact common subset is provided. In the separate count of q, only sets with both types of opening and both kinds of site can be informative. For each such set the expected value is the number of sites after a gap times the proportion of q forms in that set.

[The markup audit](scripts/tag_check.py) preserves the initial analysis as a fixed baseline, including the archived numeric certificate indexed to its 6,197 sorted forms. For the updated calculation, recognize vertically offset interruptions and remove inline hand tags before tokenization. See the [expanded sample of 6,200 forms](results/tag-check.txt). The proof and key holdout results survive.


## A known answer

[known_sounds.py](scripts/known_sounds.py) checks the two mainland calendar rules, the two lists of seven auspicious pairs and the Persian weekday endings. The Japanese print is read by eye using the three linked scans. For the spacing experiment, split the encoded mainland text at the explicit second juan milestone. Preserve every mapped character in order, restart grouping at that boundary, and omit from testing any string that occurred in the first part. There are 7,513 mapped syllables in the first part and 6,729 in the second. Use the same threshold 90 and five-letter cap as in the main Voynich holdout. For the dictionary comparisons allow first-part or all mapped syllables. The latter uses test-set knowledge by design. A correct answer recovers all the original boundaries and introduces no others. No statistical comparison treats the two languages as samples from an identical spelling process.

## The twelve sectors

[sectors.py](scripts/sectors.py) records the colour sequence from Yale image 1006194, counting clockwise from the red crescent immediately above nine. The seven records are the extra L0 inscriptions following blocks of Pb lines, as distinguished in ZL and the aligned files. The phrase “one per ruler” is an experimental assumption. The program tests all 24 orientations, checks their equivalence to the reflection rule for every seven-sector subset and enumerates two alternative comparison sets. The vocabulary and paragraph checks exclude the red outer texts. In the zodiac lookup, the joining of a multiword heading and comparisons with a whole label are explicit choices. This does not test abbreviated forms or every way of referring to planets.

## Paragraph openings

[containers.py](scripts/containers.py) records the observed vessel and plant-row counts, checks the set of panels and computes alternatives from the [three files](results/containers.txt). In addition to the ZL and IT files in `data408.py`, use [GC2a-n.txt](https://www.voynich.nu/data/GC2a-n.txt) for an offline rerun. Its SHA-256 digest is checked by the script. In this part of the study every marked beginning of a P paragraph counts, including the centred line on 101v. The IVTFF gathering and bifolio fields jointly identify a physical sheet.

[paragraphs.py](scripts/paragraphs.py) treats each internal join between successive running lines (P0 or Pc) as a possible paragraph break. Keep one question mark for each unknown sign, take the first reading of a bracket pair, remove spaces and other markup. For each of the two texts, exclude the entire gatherings Q15 and Q19 (O and S) from training. Fit a separate logistic regression with unit L2 penalty and an unpenalized intercept to the remaining marked and unmarked joins. Input includes each line length divided by the longest line on the panel, the last letter before the join, the first after, and indicators for a p or f on the preceding line and after the first character on the new line. Additional models use subsets of the training pages or features.

The [complete scores and checks](results/paragraphs.txt) give the one-based record numbers, the scores of every possible internal break in sequence, and the threshold and ranking results. The 0.5 cutoff tends to miss breaks. The within-panel comparison supplies a count from jars, plant rows or a constant of three, then takes the highest scoring joins up to this count minus one. For the other ranking test, supply one total for the whole section and take that many internal joins regardless of panel.

For an alternative way of testing the jar counts, assign a join of score p the odds p / (1 − p). A proposed count k on a panel requires k − 1 internal breaks. Sum the products of odds over all subsets of k − 1 joins, then add the logs of those sums over all panels. This treats independence as a scoring convention. Multiplying all the odds by a positive constant c adds 29 log(c) to the score of every arrangement with 45 vessels on 16 panels. Thus every arrangement has the same shift. The program checks this by direct calculation. The comparisons are descriptive and were developed after looking at the pages.
