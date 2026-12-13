# The words move with the spokes

*Research notebook 12 · 13 December 2026 · A closer look at the 28 positions on folio 69v*

[Open the wheel at Yale](https://collections.library.yale.edu/iiif/2/1006199/772,591,2300,2290/930,/0/default.jpg). Look at the mouths of the tubes just below twelve o’clock. A pale tube ends early. A dark tube reaches further out. The same alternation continues all the way round the circle. An inscription sits beyond each mouth. Which of the inscriptions would you expect to be shorter?

![The central part of folio 69v, with 28 tubes and 28 inscriptions. Beinecke MS 408, Yale.](https://collections.library.yale.edu/iiif/2/1006199/1010,830,1800,1800/full/0/default.jpg)

**My prediction was wrong.** I thought the writing above the dark tubes would be shorter because the tubes use up more space. In each of ZL, IT and RF the total length above the short pale tubes is 79 EVA letters. Above the long dark ones it is 80. Combining some multiletter sequences into single units makes the difference five units in the same direction. GC gives 72 and 77 in its own notation. The comparison cannot separate colour from length because the dark tubes are also the long ones.

I found [an earlier alternation check](https://voynichswarm.com/x/P-L4-034.html) after setting down the question. It too reports a difference of one letter across the two sets in three transcriptions. I used a different comparison. Pair neighbours and exchange the two inscriptions in each pair or leave them alone. There are 16,384 choices. With a total of 159, every possible split differs by at least one. With grouped signs in ZL, 6,144 choices differ by five or more. Pair the dark tube with its other neighbour and the count is 4,608. Shared beginnings, shared endings and complete matches also give little support to separate classes.

## What moved

I estimated the near and far ends of the writing by eye and measured their distance from a common centre. The centres of the dark tube mouths are about 81 scan pixels further out on average. The inner ends of their inscriptions move about 74 pixels out and the outer ends move about 69. The average written span changes by only about five. The measurements are estimates. I could see the colours while making them.

For a second check I used only the angles to the labels I had marked earlier for [the Wall and Net experiment](https://kb.cuveebits.com/s/general/p/QHm9QIP5NY). I threw away their distances from the centre. The program searched the same range of distances at all 28 angles, selecting dark brown pixels as a rough way to locate writing. Each label gets one number, the median distance of those pixels from the centre.

| Check | Pale mean | Dark mean | Difference | Dark further out than neighbour |
| --- | --- | --- | --- | --- |
| Midpoints by eye | 580 | 651 | 71 | 28 of 28 |
| Brown pixels at observed angles | 600 | 657 | 57 | 26 of 28 |
| Brown pixels at evenly spaced angles | 600 | 638 | 38 | 20 of 28 |

These are distances in the native Yale scan, rounded to the nearest pixel after calculating each mean and difference. Each dark sector is compared with both neighbours. The 28 comparisons share measurements. The observed angles use some human judgement. The evenly spaced version starts the first sector one twenty-eighth of a turn clockwise from nine. Move that ideal grid three degrees and the difference almost disappears. An ideal grid sometimes misses the writing and picks up a different mark. The colour rule also picks up parts of the drawing and of the surrounding text.

The surviving impression is that **the positions of the inscriptions follow the ends of the tubes**. The layout is consistent with planning for a specific label at each point. We cannot tell which was drawn first, or whether the names belonged to stars, to parts of the drawing, or to something else.

## A four-step temptation

Starting with transcription record 4 just above nine, look at records 29 and 5. Count clockwise across the start of the list. Both read `okeody`. Now compare 14 and 18. Both read `okeod`. Two different spellings each repeat four positions apart.

Four was noticed afterwards. Take all possible placements of the repeated groups. In RF there are two pairs. In 663 of 8,775 placements, or 7.6%, the two pairs share *some* distance. In ZL and IT, record 27 is another `okeod`. Now the pair can match any of three distances in the triple. The count rises to 15,288 of 70,200, or 21.8%. RF has `okead` at 27. I would hesitate to build a sevenfold calendar out of a coincidence that depends this much on one letter.

[Catalogue and interlinear reading](https://www.voynich.nu/q10/index.html#f69v) · [Measured points](https://github.com/LeoStehlik/voynich-notes/blob/main/results/f69v-points.csv) · [Spelling checks](https://github.com/LeoStehlik/voynich-notes/blob/main/results/spokes.txt) · [Pixel checks](https://github.com/LeoStehlik/voynich-notes/blob/main/results/ink.txt) · [Method](https://github.com/LeoStehlik/voynich-notes#the-spokes)
