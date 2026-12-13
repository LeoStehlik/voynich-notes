# Hide the jars and keep the writing

*Research notebook 11 · 13 December 2026 · A check on the previous observation*

[Notebook 10](https://kb.cuveebits.com/s/general/p/qWKJqKheDo) asks whether vessels mark entries. There is a trap. The people who marked the paragraphs could see those vessels. Can we recover the same breaks if the program sees only the writing?

## What the program knew

I left out both gatherings containing the jar panels. From other parts of the book I learned which pairs of consecutive lines tend to straddle a paragraph break. I gave the program line boundaries, relative lengths, the last letter on one line, the first on the next, and two indicators for the signs transcribed as `p` or `f`. [Patrick Feaster, 2022](https://ceur-ws.org/Vol-3313/paper12.pdf#page=1) discusses the long-noticed preference of some signs for the beginnings of paragraphs.

For all 16 jar panels I removed the captions, paragraph marks, notes, spacing, drawings and interruption signs from the predictor’s input. The written lines stayed in order. The program had no line numbers or information about the amount of blank space between lines. It treated the first line of every panel as given and evaluated all 208 remaining possible starts. I had seen the pages and counts when I designed the experiment. This is a test of transfer, not a fully blind study.

## A success you can locate

[On 100r](https://collections.library.yale.edu/iiif/2/1006248/140,74,2490,3450/765,/0/default.jpg), read the four lines under the top two rows of plants. Now skip the pictures and continue at the next written line. Both models gave their highest score to this join, 0.878 in ZL and 0.887 in IT. This is the one place where both transcriptions mark an internal break. On [the reverse](https://collections.library.yale.edu/iiif/2/1006249/590,53,2325,3500/739,/0/default.jpg), the largest score at any join was below 0.10 in each reading. These scores are useful for ranking. They are not calibrated confidence estimates.

At a fixed cutoff of 0.5 the two models each flagged **20** internal starts. **19** in each case agreed with the respective transcription. The one wrong call in both was on 99r. Both put the break one line too late, after a very short line. The programs missed 9 of 28 internal starts in ZL and 12 of 31 in IT.

## The inconvenient part

Only five panels offer different counts for the jars and plant rows. All five have **fewer jars than rows**. A program that misses breaks could look unusually good at choosing jars.

* At the original cutoff, both programs recover the jar count on all five. Over all 16 panels they recover it on nine. They recover the plant row count on four.
* I forced each model to pick the full number of internal breaks marked throughout the section, taking its highest scores anywhere. This supplies a total without telling it the count for a particular panel. Only three of the five panels now agree with the jars in either reading. On the other two, ZL agrees with the rows twice. IT agrees with the rows once.
* I also kept the total of 45 vessels constant and tested all 72 ways of exchanging counts between panels on the same folded sheet with the same row count. The writing alone placed the actual arrangement **12th of 72** in both readings. With just the letter features it placed 5th and 2nd. With just line lengths it placed 20th and 24th. There is no unique recovery of the sequence of jars.

The last comparison uses the full set of possible boundaries on each panel. Its score is invariant if we multiply the model’s odds of a break everywhere by the same number. That helps with a general tendency to undercount. It cannot remove other effects of layout.

## Give the reader a hint instead

Suppose we already know how many entries to look for. Choose that many minus one new openings on each panel, using the strongest signals in the writing. Can we now locate the marked internal breaks?

| Hint | Calls | Right in ZL | Right in IT | Panels exactly right in ZL | Panels exactly right in IT |
| --- | --- | --- | --- | --- | --- |
| Count the jars | 29 | 25 | 25 | 12 | 9 |
| Count plant rows | 35 | 25 | 25 | 8 | 6 |
| Always expect three entries | 32 | 24 | 24 | 8 | 6 |

The plant rows spend six extra guesses without finding any additional breaks. Across both readings the jar rule finds 25 with just four wrong calls. On **the actual photograph, 99v**, the human markings give starts at records 10, 21, 32 and 37. With the four-jar hint IT gets them all. ZL chooses 41 in place of 37. In both readings the evidence for the last break is very weak. The example was chosen to show how the result changes.

On [89r2](https://collections.library.yale.edu/iiif/2/1006233/5210,60,3830,3600/1070,/0/default.jpg) each program sees just the three passages the human readers marked. Insisting on a fourth to match the four vessels forces an additional break at record 14. It has a score below 0.10 in both transcriptions. This is evidence against an exceptionless rule.

**Conclusion.** For these pictures, knowing the vessel count can help a reader divide up the writing. A page designer fitting several elements into the same space could create the pattern. It cannot tell us whether the divisions are remedies, categories, copied passages, or something else. A human reader given images with the vessels hidden would still be a valuable independent check.

[Method and assumptions](https://github.com/LeoStehlik/voynich-notes#paragraph-openings) · [Code](https://github.com/LeoStehlik/voynich-notes/blob/main/scripts/paragraphs.py) · [Scores for the test panels](https://github.com/LeoStehlik/voynich-notes/blob/main/results/paragraphs.txt)
