# Which shoulder did the visitor touch?

*Research notebook 13 · 13 December 2026 · A test where a variation between copies makes a puzzle easier*

An astrologer has a problem. The person standing in front of them cannot remember their birth station. How could the astrologer look it up?

The [*Xiuyao jing*, Taishō 21, 392b–c](https://dlbs.liberal.ntu.edu.tw/FULLTEXT/sutra/T/T21n1299.pdf#page=15) tells the reader to notice where the visitor first touches their body. The right shoulder gives 張, the left shoulder 翼. A hand gives 軫, the same station that [Ennin associated with a Sunday in 849](https://kb.cuveebits.com/s/general/p/NT2kthMBsq). The text maps 28 positions from the head down to the feet, including the Ox station at the navel. This describes a historical method of divination. [Jeffrey Kotyk, PDF pp. 132–133](https://libraryoflilith.com/wp-content/uploads/2023/01/Buddhist_Astrology_and_Astral_Magic_in_t.pdf#page=132) discusses the procedure and a different Indian parallel.

## Two words change places

I numbered this particular list from the head, 昴. Four body descriptions come in pairs.

| Positions | Which part | Stations in order | Taishō text | Wakita print |
| --- | --- | --- | --- | --- |
| 9 and 10 | Shoulder | 張, 翼 | Right, left | Right, left |
| 15 and 16 | Arm | 房, 心 | Right, left | Right, left |
| 18 and 19 | Flank | 箕, 斗 | Right, left | **Left, right** |
| 24 and 25 | Thigh region | 室, 壁 | Right, left | Right, left |

In [the Japanese printing, p. 36, scan 21](https://upload.wikimedia.org/wikipedia/commons/3/39/NDL817827_%E5%AE%BF%E6%9B%9C%E7%B5%8C_-_%E7%B8%AE%E5%88%B7.pdf#page=21), read down the second main column from the left on the **right-hand page**. Look for 左 next to 脇 and 箕, followed by 右 next to 脇 and 斗. Compare [the corresponding sentence](https://github.com/cbeta-org/xml-p5/blob/7a838f655fbcc8232caccf9c155857e658452779/T/T21/T21n1299.xml#L693-L694) in the Chinese edition.

I noticed the reversal in the print, then checked the editor’s record of alternative readings. [Notes 32 and 33](https://github.com/cbeta-org/xml-p5/blob/7a838f655fbcc8232caccf9c155857e658452779/T/T21/T21n1299.xml#L2149-L2150) report the same reversal under 明. [CBETA’s key](https://cbeta.org/en/witness-sigla) identifies this as the Ming Jiaxing edition. The [Japanese print dates to 1897](https://ndlsearch.ndl.go.jp/en/books/R100000002-I000000462270). What it shares here with a much older witness can be as small as a switch between left and right. One agreement cannot establish who copied whom.

### Does the agreement last?

I chose five consecutive variant notes in a different chapter before reading the matching detail in the 1897 print. Here are all five, including the doubtful ones. Compare [the Star entry](https://github.com/cbeta-org/xml-p5/blob/7a838f655fbcc8232caccf9c155857e658452779/T/T21/T21n1299.xml#L387-L389), [notes 16 to 20](https://github.com/cbeta-org/xml-p5/blob/7a838f655fbcc8232caccf9c155857e658452779/T/T21/T21n1299.xml#L1979-L1983) and [the left page of scan 12, p. 19](https://upload.wikimedia.org/wikipedia/commons/3/39/NDL817827_%E5%AE%BF%E6%9B%9C%E7%B5%8C_-_%E7%B8%AE%E5%88%B7.pdf#page=12). Locate the column beginning 星六星.

| Note | Taishō | Ming variant | My reading of the print |
| --- | --- | --- | --- |
| 16 | 猛 | 牆 | Looks like 船. Uncertain |
| 17 | 毘 | 略 | Looks like 毗, close to the first |
| 18 | 卒 | 六十 | 六十 |
| 19 | 消 | 稻 | 稻 |
| 20 | 亦 | 不 | 不 |

Notes 18 and 19 concern one expression. They should not be counted as independent evidence. Note 20 changes the instruction under that star from *also suitable for sowing the five grains* to *unsuitable for sowing the five grains*. A small difference can change what a reader would actually do. When we consider whether the Voynich might contain much older knowledge, this is a reason to compare details inside a passage, even if its overall design survives.

## Make a small Rosetta Stone

Imagine someone took just the body descriptions, copied them in sound spellings and arranged them around a circle. I made a trial list from the [electronic text](https://github.com/cbeta-org/xml-p5/blob/7a838f655fbcc8232caccf9c155857e658452779/T/T21/T21n1299.xml#L683-L699). I used a fixed spelling per character from the [digital *Menggu Ziyun*](https://github.com/nk2028/menggu-ziyun-data/blob/9e4bc2d2f80e919929238a70c07f4dd730d86a6f/data.tsv), switched the flanks, and gave the individual signs arbitrary Latin letters. I copied only the reversal from the Ming reading. This puzzle is an experiment I made.

| Positions | First inscription | Second inscription |
| --- | --- | --- |
| 9 and 10 | `ABCDEF` | `GHDEF` |
| 15 and 16 | `ABCIB` | `GHIB` |
| 18 and 19 | `GHJE` | ? |
| 24 and 25 | `ABCKLMNB` | `GHKLMNB` |

If you guessed **`ABCJE`**, you have just restored a word without knowing its pronunciation. In each pair, the part left over after removing `ABC` or `GH` is the same. In the exceptional pair the two openings exchange places.

The program sees all 28 entries without the table above. It knows the relative positions of the four expected pairs. It tries every start, both directions, both possible ends for the changing piece, and both orders for the flanks. It tries every cut leaving a nonempty shared part and two different nonempty side markers. The side markers must be the same throughout. No particular marker length is assumed.

**My first expectation of a unique solution was wrong.** The gaps from the first of each pair to the next are 6, 3 and 6. With right first every time, reversing the circle and exchanging right and left gives a second fit. The flank reversal breaks that symmetry. It leaves one solution. Both results hold for the character list and the sound spellings, in every rotation, with either direction of traversal and either direction of writing.

Now erase one entry at a time. In both versions the program restores all eight members of pairs uniquely. For each of the other twenty positions it gives no prediction. Even when the direction remains ambiguous, the missing word can be certain under the rule.

## Try it on the Voynich

On [folio 69v](https://collections.library.yale.edu/iiif/2/1006199/1010,830,1800,1800/full/0/default.jpg), use the same search on the 28 inward inscriptions. In ZL, IT, RF and GC, **at most one of the four pairs** fits a common change at the required positions. That holds for both orders of the flanks, every ZL alternative and the grouped EVA readings. Discard all position requirements and the most any two markers can produce is two distinct shared stems, even allowing the same inscription to be reused. We wanted four.

This excludes a direct copying of these four pairs as complete, consistently separable side and body expressions on this wheel. It leaves open abbreviations, words that change with their neighbours, a different list, names of the stations themselves, and other kinds of phonetic writing. We have no evidence that the figures on folio 77v enact this procedure. The comparison shows how a book can connect an ordinary gesture to the sky, and how an inherited irregularity could help us read one.

[Program](https://github.com/LeoStehlik/voynich-notes/blob/main/scripts/shoulders.py) · [Results and controls](https://github.com/LeoStehlik/voynich-notes/blob/main/results/shoulders.txt) · [Assumptions](https://github.com/LeoStehlik/voynich-notes#the-shoulder-test)
