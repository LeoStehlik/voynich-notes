# Three stars spell a question

*Research notebook 16 · 13 December 2026 · A pencil puzzle on the other half of the sheet*

Cover the last two characters of `otolor`. On the [field of 29 stars](https://collections.library.yale.edu/iiif/2/1006196/170,180,2540,3380/1280,/0/default.jpg), look to the far right, about halfway between the two large faces. A little star with an open centre carries what is left.

Uncover the label. This time cover the middle two. Look low on the left. Finally cover the first two. Look for the dark-centred star a little above and to the right of that one.

| Cover | Keep | Complete inscription beside a star | Address |
| --- | --- | --- | --- |
| Last pair | `ot` + `ol` | [`otol`](https://collections.library.yale.edu/iiif/2/1006196/2025,1430,380,270/full/0/default.jpg) | 68r1.25 |
| Middle pair | `ot` + `or` | [`otor`](https://collections.library.yale.edu/iiif/2/1006196/263,1750,336,272/full/0/default.jpg) | 68r1.26 |
| First pair | `ol` + `or` | [`olor`](https://collections.library.yale.edu/iiif/2/1006196/482,1560,309,247/full/0/default.jpg) | 68r1.20 |

The [older interlinear transcription](https://www.voynich.nu/q09/f068r1_tr.txt) gives the same readings under S.21, S.22 and S.16 in H, V and U. The [description of the foldout](https://www.voynich.nu/q09/index.html#f68r1) puts this star field on the same piece of parchment as the red crescent. There is no drawn line joining the three stars. Their order here comes from the spelling.

## Work backwards

Forget the longer caption. From the first two star labels we get two possible endings for `ot`. The third label gives their order, `ol` before `or`. Reading each block once, the result is **`ot · ol · or`**. That is precisely what the scribe put under the red crescent on 67r2 and a second scribe put below the right branch on 77v, in the current attribution of hands.

This was a discovery made with the answer in view. To see how many other answers the same trick would admit, I wrote a search that takes neither a target string nor a particular page as input. For each panel take its single, legible label records. Find any different blocks A, B and C for which AB, AC and BC are three distinct, complete labels on that panel. Begin with two typed characters per block. There is no requirement that any block start with `o`.

## What came back

| Reading, doubtful spaces joined | All label records | Clean single groups | Panels with at least three different four-character labels | Successful panels |
| --- | ---: | ---: | ---: | ---: |
| ZL 3b | 1,029 | 831 | 16 | 1 |
| IT 2a | 883 | 733 | 16 | 1 |
| GC 2a | 1,011 | 839 | 20 | 1 |
| RF 1b-er | 1,029 | 905 | 16 | 1 |

Every search returns 68r1 and the same three label locations. In GC's V101 alphabet the construction is `ok · oe · oy`. Splitting doubtful spaces gives the same answer. Restricting the search to the 629 record addresses with a single clean group in all eight runs does too. The EVA result also survives treating common combinations such as `ch` and `sh` as single units. These checks test sensitivity to editorial choices. They all concern one book.

Now examine the result independently of the stars. Which strings occur exactly twice as clean groups in the whole transcription, both times as entire labels on different panels? In the first ZL run six strings qualify. Only **one pair of record addresses** qualifies in every run, 67r2.62 and 77v.4. Drop the spaces inside records and look for the sequence even inside longer words. The same two records are all we find. Explicit drawing breaks and unreadable marks still interrupt a search. None of the five other orders of these three blocks occurs as a clean group.

This is why I keep coming back to the little inscription. Two different ways of sorting labels, by their whole-book occurrence and by the pieces we can recover on one panel, both single it out. The second test was designed with the first inscription already in mind.

## A trap inside the puzzle

In ZL there are only **four** clean four-character labels on 68r1. They are `otys`, `olor`, `otol` and `otor`. Write the two halves on separate slips.

| Beginnings | Endings |
| --- | --- |
| `ot`, `ol`, `ot`, `ot` | `ys`, `or`, `ol`, `or` |

Reassign the four endings. Three beginnings are identical. To avoid a repeated label they must take three different endings. The remaining `ol` must therefore take the extra `or`. Every assignment with four distinct results gives back the original set. Of 24 permutations of the slips, 12 keep all labels distinct. **All 12 produce the puzzle.** The same is true in IT and RF. GC has eight four-character labels on the panel. In that alphabet 1,440 of 36,000 assignments with distinct results work. On the same four physical records the original constraint returns.

Try moving entire labels instead. Preserve the observed counts of these three forms, shuffle four-character labels among their own positions and ask how often all three share some panel. In ZL the comparison depends sharply on which labels we exchange.

* Among all 94 four-character label positions the fraction is about 0.84%.
* Among the five astronomical `Ls` positions of that length, four are on 68r1. The other is on 68r3. The fraction rises to **40%**. Three prescribed forms fit whenever the lone outside position gets one of the other two.
* Preserve label role and the first two characters together. Now the 68r1 result is forced in the ZL run.

The program also counts matches for every possible triple, using exact fractions and inclusion-exclusion. For ZL there are 17 constructions if all the book's labels can be pooled. Under unrestricted reassignment the expected number of panel-and-triple hits is 0.205. Preserving label role and initial pair raises it to 1. These figures concern different assumptions. None is a measured probability of intention, and we chose the puzzle after reading the caption.

## Where the rule breaks

Two other single-label types in ZL have the form `o?o?o?`. Apply the same eraser.

* `otokol` on 88v would need `otok`, `otol` and `okol`. `otok` never appears as a clean group in this run.
* `otodol` on 68v3 would need `otod`, `otol` and `odol`. The first and last are absent as entire clean labels. RF also differs on the starting word.

Unequal cuts allow three further constructions in ZL. One gives `opchdain` on the Rosettes foldout, with only one full label occurrence. Apply the fixed rule to entire panels of paragraph text and 125 constructions appear. In 26,816 overlapping stretches of 29 paragraph groups on single panels, 74 stretches allow some construction and none produces this one. Prose and isolated captions have different habits. Those overlapping stretches cannot be counted as independent trials.

I would keep the recovered spelling and withhold the proposed grammar. We have no evidence that these divisions are sounds, that the writer joined star names, or even that the pictures denote stars in the modern astronomical sense. The shorter form does, however, suggest a test on **both photographs that started this investigation**.

[Search and independent enumeration](https://github.com/LeoStehlik/voynich-notes/blob/main/scripts/star_pairs.py) · [Complete output](https://github.com/LeoStehlik/voynich-notes/blob/main/results/star-pairs.txt) · [Transcription sources](https://www.voynich.nu/transcr.html) · [Back to the photographs and Aries](https://github.com/LeoStehlik/voynich-notes/blob/main/notes/17-trail.md)
