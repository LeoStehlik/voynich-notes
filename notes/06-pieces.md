# What if the spaces are misleading?

*Research notebook 06 · 13 December 2026 · A test without a guessed alphabet*

**Update.** [The markup check in notebook 07](07-gap.md) adds three rare forms to the initial 6,197. On the expanded sample the two-piece bounds are 1,082 to 1,206. The earlier numbers below are preserved so the proof can be reproduced.

A space in the Voynich manuscript could separate syllables, words or groups of several words. Is it possible to give a precise answer to even one version of this question? Here is an experiment based on the letters visible in the two modern readings. The result is a statement about strings. We never have to declare that a Voynich character makes a particular sound.

## Suppose a group has at most two pieces

Take `otan`. Mark the second letter, `t`. No matter where we place the cut, one of the resulting pieces has to cover the marked letter.

| Reading | Piece containing the marked letter |
| --- | --- |
| otan | otan |
| o · tan | tan |
| ot · an | ot |
| ota · n | ota |

Now take `chtl` and mark its third letter. The possibilities are `chtl`, `htl`, `tl` and `cht`. The two sets have no member in common. So those two marks require at least two different pieces. All cuts are allowed, even inside combinations such as EVA `ch`.

I found 1,082 such marked forms whose sets are all disjoint. This proves that **at least 1,082 different pieces** are needed to build the full sample with one or two pieces per group. It leaves the scribe completely free to choose where to cut each form. A different construction actually spells all the forms with 1,207 pieces. The true minimum lies between the two numbers.

The [certificate](https://github.com/LeoStehlik/voynich-notes/blob/main/results/two-piece-proof.csv) lists the index of each selected form in the sorted vocabulary and the position marked, both counting from zero. The [verification code](https://github.com/LeoStehlik/voynich-notes/blob/main/scripts/units.py) tries every split independently and checks for overlap. Anyone can check this lower bound without trusting the procedure that chose the 1,082 witnesses.

## Why this is a narrow result

The sample contains complete lowercase strings seen by both IT and ZL on matching records. For each string, count at most the smaller number of occurrences on each record. This accounts for a disputed space without requiring the same word number. It does not ensure the two transcribers identified the same exact ink strokes. Two transcriptions of one manuscript are correlated.

| Selection | Forms | At least this many pieces | A construction using this many |
| --- | --- | --- | --- |
| Same record in both readings | 6,197 | 1,082 | 1,207 |
| Same record with uncertain spaces separated | 6,146 | 1,050 | 1,166 |
| Present under both spacing choices | 5,925 | 1,034 | 1,152 |
| Same word position on records of equal token count | 4,600 | 886 | 988 |
| Fully identical clear records only | 3,144 | 690 | 773 |
| Forms with at least two matched occurrences | 2,118 | 311 | 334 |
| Chinese text T1299 grouped into pairs | 3,773 | 555 | 592 |

The [digital *Menggu Ziyun*](https://github.com/nk2028/menggu-ziyun-data) supplies 853 different ’Phags-pa spellings, or 2,140 combinations if the tone field is distinguished. Suppose a writer uses only those 853 syllables, one fixed spelling per syllable, no other signs and at most two syllables per space-delimited group. That exact model is too small for the full sample. Marking tones or adding variable spellings, names, prefixes or copying errors can change the result. The inventory cannot represent all historical Chinese varieties.

**The rare forms matter.** Of the 1,082 chosen examples, 1,033 appear only once in the matched sample. The measured constraint weakens considerably with the strictest filters. No conclusion that all forms are genuine, or that a language is impossible, follows from this exercise.

On the real Chinese control I assigned the same ’Phags-pa spelling to each character throughout, grouped successive syllables in pairs and erased the internal boundary. The spelling actually uses 566 syllable forms. Our computed bounds of 555 and 592 contain that known construction. The original spelling need not use the smallest possible inventory.

## Add just one more piece

A search allowing up to three pieces per written group constructs the entire sample with 483 arbitrary strings. After limiting each piece to five EVA letters I found a slightly better construction using 478. Neither is claimed to be minimal. This shows how the assumption about spacing affects what we can rule out.

The pipe inscription is a useful example. When I set aside the two whole gatherings containing f77v and f99v, the other pages suggested 455 pieces. None of the 703 new forms in these two gatherings occurred in the training vocabulary. The program could construct 657 of them. Of those, 608 admitted several different splits. It could read the same caption as `ol · kee · dal`, `olk · ee · dal` or `olkee · dal`, among other choices. None of these divisions has a demonstrated meaning.

## Could a meaningless shuffle also pass?

Hold the 455 pieces fixed. For each group length separately, shuffle the letters in each column. Then perform the same experiment in a way that also keeps each adjacent pair or each three-letter sequence at its original position, counted across all words of that length. For example, when keeping triples, two strings that have reached the same last two letters may exchange what follows. The last two letters determine which pool supplies the next one.

| Material tested | Forms constructible out of 703 |
| --- | --- |
| Actual unseen forms | 657 |
| Letters shuffled within each position | 189.6 on average |
| Adjacent pairs preserved by position | 635.2 on average |
| Three-letter patterns preserved by position | 656.1 on average |

The last comparison spans 647 to 664 successes over 200 shuffles. Those controls can regenerate original forms. Restricting that comparison to the newly made strings absent from the entire original sample, about 342 per run, still gives 91.6% coverage. In the corresponding original slots the figure is 92.8%. These are diagnostic comparisons. I tried several inventory settings and had already inspected both pages. This was a computational holdout, never a blind discovery sample.

**What I would trust.** The text has reusable local patterns. That alone cannot identify sounds, syllable boundaries or a language. A real advance would be a fixed set of readings that predicts the next inscription in a known sequence, including an odd exception, without picking a fresh split after seeing it.

[Detailed run and settings](https://github.com/LeoStehlik/voynich-notes/blob/main/results/units.txt) · [Earlier sound tests](https://github.com/LeoStehlik/voynich-notes/blob/main/notes/03-sounds.md)
