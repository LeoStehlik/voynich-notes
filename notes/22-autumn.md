# Can we find autumn with the headings hidden?

*Research notebook 22 · 13 December 2026 · The [order test](https://github.com/LeoStehlik/voynich-notes/blob/main/notes/19-questions.md) and two readable comparisons*

The experiment nearly tripped over its own example. On the [page about peas](https://www.moleiro.com/en/books-of-medicine/tacuinum-sanitatis/miniatura/5e86fca57a338) the Latin for cold is *frigida*. On [the page about autumn](https://www.moleiro.com/en/books-of-medicine/tacuinum-sanitatis/miniatura/903) it is *frigidus*. Different endings. We know the two entries share a quality in this medical system. A reader who had lost the language and could only recognise identical words would have missed it. I follow the catalogue's “peas” for the legume it calls *cicerchia*.

So take away the entire opening statement of qualities. Take away the recurring headings too. Can we still tell whether the writer is asking the same questions in the same order?

## How to read without a dictionary

When two forms each appear just once in a passage and on different lines, record which comes first. If the pair occurs that way on at least three different pages or panels, learn the more frequent order across passages. Ignore ties. Keep the rules and turn to a different part of the book.

I tried this on the Latin in the [Paris *Tacuinum sanitatis*, BnF Latin 9333](https://www.moleiro.com/en/books-of-medicine/tacuinum-sanitatis). The first 25 examples include the peas. I put 34 later ones aside, starting with summer. Every recurrent word the test could use got an arbitrary code. It knew no Latin.

**In autumn it made three predictions.** One recurring form should come before two others. The other two should come in a particular order. All three comparisons worked. Here are the words again, in their original places.

1. *cum*, a little word meaning “with”, occurs in the passage about countering the harm of the season. This is where bathing comes in.
2. *iuuenibus*, young people, occurs among those for whom it is suitable.
3. *regionibus*, regions, occurs in the part about which places suit it.

We recovered an order. We could not have guessed from that order that we were reading about autumn. Those three votes also depend on just three words.

Across the later entries, **170 of 180** eligible pairs came in the predicted order with the heading words masked. Thirty of the 34 entries contributed. When both words had to be away from the first and last lines, **67 of 71** still worked. Dropping every comparison involving the two busiest forms left 35 of 40 for the whole passages.

## What happens in the Voynich?

I learned which marks tend to come first in the big herbal illustrations and tried those rules on the small passages with stars in the margin at the end of the manuscript. This is where a shared order of information might have come through even without a translation.

- In ZL, the first [transcription](https://www.voynich.nu/transcr.html), the order agreed in 1,325 of 2,563 comparisons, just under 52%. Restrict the test to the **middle lines** and agreement falls to **411 of 862**, about 48%.
- In IT the corresponding figures are 1,951 of 3,754 and **578 of 1,143**, about 52% and 51%.
- The small plants and jars did a little better in the middle, 214 of 392 and 288 of 531. If the herbal rules themselves had to come from middle lines, ZL dropped to 72 of 157. The bathing pages gave 599 of 1,152 and 740 of 1,522 under the original middle test.

Why look at the middle? A word that tends to open a paragraph will beat almost anything that tends to close it. Indeed, even **within** the starred section, setting aside one folded sheet at a time gives about 53–54% over all lines and barely over 50% in the middle in both files. Leaving a sheet out of the herbals gives about 50% even over all lines.

In case we were missing the Voynich equivalent of *frigida* and *frigidus*, I also let one or two transcription characters at the end vary, leaving at least three. In the middle of the starred passages agreement ranged from 48% to 51% after rounding. This is a rough experiment. We have no reason to think a Voynich ending works like a Latin one.

I would give up the idea that a single rigid form is **plainly visible in the order of recurring whole words** across the book. A reader taught to ask the same questions about different subjects might still expect different kinds of answers, with very few words in common.

## A lesson from a poet

[Gower's fifteen stars](https://www.gutenberg.org/files/266/266-h/266-h.htm#:~:text=The%20ferste%20sterre%20Aldeboran) make a small second comparison. Learn on the first seven stanzas and test on the last eight. The order worked in **63 of 69** comparisons. Then I hid the ordinary words for star, stone and herb. There were **four** eligible comparisons left, from only two stanzas. All four happened to work. A perfect score hides an almost empty test.

The star, stone and herb still belong together in every stanza. The repeated terms that allowed a stranger to recognise their roles have gone. Imagine a book in which a drawing does the work of one of those terms. That is a reason to study what an artist chose to repeat.

## A further prediction, recorded before counting

[Jorge Stolfi's February 2026 paper, pp. 7–9](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf#page=7) suggests a specific counterpart to the final section in the Chinese *Shennong bencao jing*. He compares the entry for a rooster with a long passage on 105v beginning on line 32. The two books give almost the same **average** frequency for a proposed cue to uses. A repeated question should also leave a trace in *how widely* that cue is spread.

Set aside the rooster and the passage that suggested it. Compare the proportions of entries containing zero, one and several occurrences of 主 and 主治 in Chinese with `daiin` in Voynichese, ignoring spaces as in the paper. Try his additional spellings `dair` and `laiin` together. Check where the first occurrence falls within entries, and whether the result depends on how paragraphs are divided. A cue that introduces a customary field should be spread over entries and tend to recur in a similar part of them. A common string can also cluster in a few entries. This tests that proposed correspondence, leaving the wider history of the two traditions open.

## How to check these results

[Voynich results](https://github.com/LeoStehlik/voynich-notes/blob/main/results/order.txt) · [Code](https://github.com/LeoStehlik/voynich-notes/blob/main/scripts/order.py) · [Latin results](https://github.com/LeoStehlik/voynich-notes/blob/main/results/handbook.txt) · [Latin source list and coded words](https://github.com/LeoStehlik/voynich-notes/blob/main/results/handbook.csv) · [Poem results](https://github.com/LeoStehlik/voynich-notes/blob/main/results/stanza.txt)

I used the 59 distinct catalogue examples with a single Latin *Electio* after the frontispiece. I omitted 88v, which has two. The Latin starts at *Electio* and is wrapped into artificial eight-word lines. Shorter and longer lines and closing the gaps left by the removed words give similar results. The 13-word heading list may also remove uses in ordinary prose. These are edited extracts from a particularly regular handbook. The verse uses Gower's original line divisions as printed in the linked edition, Book VII, lines 1309–1433. Both comparisons illustrate what the method can detect. Neither is a statistically matched model of the Voynich.

In the Voynich I used ordinary P0 lines, the first available line of a panel and paragraph starts marked by the transcribers, never joining across panels. The last gathering has 285 such passages in each of ZL and IT, with some different boundaries. Those divisions need checking against the actual stars. For each main comparison I shuffled whole lines 9,999 times within their own passages. In the second test I fixed the outer lines and counted only votes whose order could still change. In ZL, 593 shuffles equalled or beat the whole-passage result in the starred section, in IT 183. On the middle lines 9,305 and 3,708 did. The files are readings of the same book and pairs can share words, lines and passages. None of these percentages measures how much of the text is meaningful.
