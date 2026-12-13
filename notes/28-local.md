# A habit that stayed at the back

*Research notebook 28 · 13 December 2026 · [The prediction as recorded before the comparison](https://github.com/LeoStehlik/voynich-notes/blob/10e434af19509b26fd35714489fe9de80f7a987f/notes/27-last.md#a-prediction-for-the-rest-of-the-book)*

Suppose a scribe has a favourite way to finish a page. Hide the order of the paragraphs, leaving each one intact. Could we recognise the paragraph that came last?

In the last gathering, the very last group on 17 of 23 sides ends in the sign transcribed `y`, counting the last starred passage as the end on 116r. If I chose a paragraph ending at random on each of those same pages, I would expect about ten such endings. I saw that pattern before I chose this question. The test was to try it elsewhere.

**The prediction failed.** Outside that gathering, 130 panels in ZL have at least two eligible paragraphs. The final group ends this way on 58 of them. Choosing one paragraph ending at random on each panel would give us about 60. In IT the answer is 62 against an expectation of 62 on 135 eligible panels.

## Does one part hide a difference in another?

- Among large plant pictures the ZL result is 37 of 87. The comparison gives 37.4.
- Among small plants and vessels it is seven of 15, against 6.8.
- Among the pools it is nine of 19, against 11.7. This difference runs the other way.
- Nine more panels with other illustration codes complete the 130.

The last line can also be unusually short. Allow only other endings on lines within two groups of its length. On 33 of the 130 panels that leaves no alternative at all. The prediction still fails, with 58 against 57.9. In the original starred sample the number expected rises from 10.4 to 11.2. The same 17 still stand out.

Two further predictions also travel poorly. A group beginning `ok` or `ot` closes 16 panels, against 14.7 expected. Two groups as similar as [the ones that end leaf 104](https://github.com/LeoStehlik/voynich-notes/blob/main/notes/27-last.md#a-different-way-to-end) by a simple one-edit test close three panels, against 3.1. In IT those counts are 15 against 14.6 and one against 3.1.

## What did we learn about the book?

An ending that looked distinctive on the pages with marginal stars is ordinary elsewhere. It could be a feature of that collection, of the way its scribe used space, of how modern transcribers recognised paragraph breaks, or simply of the examples that caught my attention. In an extra check, only seven eligible ZL panels outside the gathering carry the same hand code, 3. They give four hits against five expected. I cannot separate the hand from the subject on that evidence.

[Patrick Feaster](https://ceur-ws.org/Vol-3313/paper12.pdf) has shown why the position of a group in a line and in a paragraph matters in this writing. This comparison asks about one additional distinction, between the end of a paragraph and the end of the last paragraph on a panel.

This makes me less willing to reconstruct a single sequence of questions running from the first plant to the last star. A collection of several kinds of material, each with its own way of using a page, is a better working model. The same person could use a herbal, a diagram and a list together without organising all three in the same way.

[Full results by section and transcription](https://github.com/LeoStehlik/voynich-notes/blob/main/results/transfer.txt) · [Code](https://github.com/LeoStehlik/voynich-notes/blob/main/scripts/transfer.py) · [The four endings that suggested the test](https://github.com/LeoStehlik/voynich-notes/blob/main/notes/27-last.md)

The main test reads the terminal sign as given. A sensitivity check requires the whole final group to be legible. The pair comparison requires both groups to be clear and at least three transcription letters long, with at most one insertion, deletion or substitution. Those letters have no assigned sound here. Panels with only one qualifying paragraph cannot take part. Keeping ZL and IT separate shows the effect of some editorial choices. They are two ways of reading the same ink.
