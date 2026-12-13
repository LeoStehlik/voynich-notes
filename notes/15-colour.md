# Which way does a crescent face?

*Research notebook 15 · 13 December 2026 · A comparison with a known lunar diagram*

The quickest experiment in this notebook needs no transcription. Open [the Voynich wheel](https://collections.library.yale.edu/iiif/2/1006194/2380,125,2540,2580/1250,/0/default.jpg). Choose one little face. Turn the page so the big star in the middle of the wheel lies directly **below** that face. Now look for the coloured crescent.

It is on your left. Try the face opposite. Turn the page again.

**All twelve keep their crescents on the viewer's left.** Six crescents are red and six are yellow. Several yellow patches are very pale. The first face in our count is just above nine o'clock. Going clockwise, the colours read `R Y R Y R Y Y R R Y R Y`. The pair of yellows and pair of reds break the alternation. [Note 09](https://github.com/LeoStehlik/voynich-notes/blob/main/notes/09-mirror.md) follows the resulting reflection symmetry.

## What would we expect in an actual phase diagram?

The Walters Art Museum holds a [late twelfth-century English diagram of the Moon's phases](https://art.thewalters.org/object/W.73.4R/) in a manuscript of Bede. The Sun is on the right, the Earth at centre. The painter used yellow for the illuminated part of seven discs. Start near two o'clock and move counterclockwise. The yellow grows towards the left side of the wheel and dwindles again on the way back. Red writing gives the days.

The text and the accompanying imagery establish what that diagram is about. It makes a useful test of whether a simple measurement on a photograph can see the effect.

## Two different questions about the paint

**Where is it?** For each disc measure red minus blue in the red, green and blue channels of the photograph. Both yellow and red areas tend to have higher values than the surrounding parchment. Compare the two halves of the disc using the direction to the wheel centre. We leave pixels exactly on the dividing line out of both halves. On the Voynich sheet the left half wins twelve times. Use the fixed left and right sides of the page instead and the count splits six to six.

**How much is there?** For each disc subtract the median red-minus-blue value of a nearby ring of parchment and ink. Average the excess inside the disc. Use the angle of that disc around the wheel to predict this quantity. Fit a constant plus one sine and one cosine. This allows one high point and one low point anywhere in a circuit. No assumption about which way to read or where to put the Sun is needed.

| One cycle at the marked centres | Walters W.73, 4r | Voynich MS 408, 67r2 |
| --- | ---: | ---: |
| Discs | 7 | 12 |
| Variation in colour excess described by the curve | 92.28% | 3.79% |
| Prediction error divided by error using the other discs' mean | 0.184 | 1.439 |
| Range of variation described when sampling changes | 78.36% to 96.09% | 0.44% to 18.36% |

For the third row, cover one disc, fit to the others and predict the hidden disc. Repeat until each has been hidden once. Compare the total squared errors. A value below one means the angle helped. Knowing the angle helps enormously on the known phase chart. In this model it makes predictions worse for the Voynich faces.

## How fragile is that result?

I marked centres by eye before running the measurements. The primary radii are 35 pixels in the Yale file and 40 in the Walters file. Move each set of centres by every combination of minus four, zero and plus four pixels horizontally and vertically. Try radii six pixels smaller and larger too. The background ring scales with the radius, from 48/35 to 65/35 of it.

* All 324 Voynich measurements still favour the local left half. These are 27 overlapping checks on the same twelve faces. The centre of mass of positive excess sits on the left in 321. The three exceptions are face 12 at the widest radius.
* In the primary sample the visual red and yellow groups also separate by red minus green. Allow them different mean levels. Adding a cycle still predicts held-out discs worse than those two means alone, by a factor of 1.413.
* The known example has only seven discs, an easier fit. Take every seven out of the twelve Voynich discs, keeping their actual angles. Even the best of 792 groups falls short of the Walters fit. These recombinations overlap extensively.

The photographs come from different institutions, with different lighting, colour processing, ink and backgrounds. The numbers describe pixel colours. They cannot identify a pigment or establish whether a painter meant light or shadow. A phase sequence conveyed through text, symbols or a different graphic convention remains possible.

My reading of the picture is that **each compartment carries the same kind of lunar emblem**. Its label or colour may distinguish the cases. The twelve faces could indicate twelve occasions, but we have no warrant to call them twelve months, eclipses or stages of a treatment. For the next experiment, set aside the paint and look at the stars on the other leaf.

## Images and repeatable measurements

* [Beinecke Rare Book and Manuscript Library, Yale University, MS 408](https://collections.library.yale.edu/catalog/2002046?child_oid=1006194), f67r2. The [exact IIIF region](https://collections.library.yale.edu/iiif/2/1006194/2380,125,2540,2580/full/0/default.jpg) is stored as `notes/plates/ms408-67r2.jpg`.
* [The Walters Art Museum, Baltimore, W.73.4R](https://art.thewalters.org/object/W.73.4R/), acquired by Henry Walters, 1903. The museum supplies [the photograph](https://art.thewalters.org/images/art/CPS_W.73.4R_Fp_DD.jpg) under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). It is stored as `notes/plates/walters-w73-4r.jpg`.

Run `python3 -B scripts/moon_colour.py` with NumPy and Pillow. It verifies both images by SHA-256. The option `--fetch` requests them again from the institutions. Coordinates and the sampling equations are in the [script](https://github.com/LeoStehlik/voynich-notes/blob/main/scripts/moon_colour.py). See [individual disc measurements](https://github.com/LeoStehlik/voynich-notes/blob/main/results/moon-colour.txt) and [the three stars](https://github.com/LeoStehlik/voynich-notes/blob/main/notes/16-stars.md).
