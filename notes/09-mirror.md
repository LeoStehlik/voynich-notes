# The mirror across the moons

*Research notebook 09 · 13 December 2026 · A check on the seven-planet reading of folio 67r2*

Look at the right half of [this foldout at Yale](https://collections.library.yale.edu/catalog/2002046?child_oid=1006194). This is the wheel with the little red crescent that shares an inscription with Leo’s bathing page. The colours almost alternate. At about three o’clock there are two yellow crescents together. A little further round there are two red ones together.

![Folio 67r2. The red and yellow crescents around the central star. Beinecke MS 408, Yale University.](https://collections.library.yale.edu/iiif/2/1006194/2390,120,2520,2560/1250,/0/default.jpg)

Imagine folding the wheel on a line from roughly ten o’clock to four o’clock. A red crescent meets a yellow one in all six pairs. Try any of the other five folds between sectors and it works in only four pairs. Here a fold means pairing whole sectors in order. The hand-drawn angles vary.

## Seven extra inscriptions

The [illustrated catalogue](https://www.voynich.nu/q09/index.html#f67r2) mentions the suggestion that seven pieces of isolated writing could represent planets. Researchers in the [October 2023 Voynich Ninja discussion](https://www.voynich.ninja/thread-4089.html), including oshfdk and nablator, [already identified the two ways to place the domiciles](https://www.voynich.ninja/thread-4089-post-56491.html) and discussed the colours. This notebook checks the pattern and what it predicts elsewhere. It makes no claim to have discovered the proposed names.

Ancient astrologers associated each sign with a ruler, counting the Sun and Moon among the seven. The Moon governs Cancer and the Sun governs Leo. The five other rulers have two signs each, arranged symmetrically on either side. Read [Ptolemy, *Tetrabiblos* I.17](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Ptolemy/Tetrabiblos/1b%2A.html), [the assignments in the Chinese *Xiuyao jing*](https://dlbs.liberal.ntu.edu.tw/FULLTEXT/sutra/T/T21n1299.pdf#page=4), or [the wheel on the left of Wakita’s scan 7](https://upload.wikimedia.org/wikipedia/commons/3/39/NDL817827_%E5%AE%BF%E6%9B%9C%E7%B5%8C_-_%E7%B8%AE%E5%88%B7.pdf#page=7). A single convention crossed languages and centuries.

Begin with the sector immediately above nine o’clock and count clockwise. Notice the isolated inscription `okal` just before the top, in sector 3. The next table distinguishes the visible features from the trial readings. The question is whether each ruler has **one** special inscription in either of its possible homes.

| Matched sectors | Crescent colours | Extra writing in | Trial assignment |
| --- | --- | --- | --- |
| 7 and 8 | Yellow and red | Both | Moon and Sun, in either order |
| 6 and 9 | Yellow and red | 6 | Mercury |
| 5 and 10 | Red and yellow | 5 | Venus |
| 4 and 11 | Yellow and red | 11 | Mars |
| 3 and 12 | Red and yellow | 3 | Jupiter |
| 2 and 1 | Yellow and red | 1 | Saturn |

That is a real fit. One end of the line has both positions marked. Every other reflected pair has exactly one. Only the same axis works for both features. Reversing the direction exchanges the Sun and Moon while preserving the other five proposed rulers. The separate ancient scheme called exaltations gives no exact placement in either direction.

## How much of a surprise is that?

* Among all 792 ways to select seven out of twelve sectors, 336 can represent all seven rulers if we choose the orientation. With the colour fold fixed, 64 of the 792 work.
* Preserve the spacing of the actual seven inscriptions, moving the whole pattern by one position at a time. Two of twelve rotations line up with the colour axis.
* The isolated writing may be the end of a paragraph. Every one of the five sectors with two ordinary lines has it. So do two of the six with three lines. The sector with four lines has none. Keep that relationship fixed. Of the 15 possible selections, two work with the colour axis.

These are different comparisons on the same twelve sectors. They must not be multiplied. The uneven layout, a brown stain in the last sector and the modern division of writing into blocks and isolated inscriptions all matter. A colouring scheme with one swapped adjacent pair also produces a perfect colour fold. The diagram does not need a planetary meaning to have a symmetry.

## Make the reading risk a failure

If these inscriptions really name rulers and the zodiac wheels identify them in the same spelling, counterparts should be easy to look for. I joined the groups inside each isolated inscription. In each later zodiac panel I allowed a matching complete group in a band or a figure label, or a full label with internal spaces removed. A hit on either half of a split sign counted.

**Only `okal` appears.** The Jupiter reading permits Sagittarius or Pisces. There is an `okal` on [Sagittarius, f73v, record 27](https://collections.library.yale.edu/catalog/2002046?child_oid=1006207). There is none on Pisces. The same form also occurs on Taurus, Gemini and Libra in ZL with uncertain spaces joined. IT and RF differ about some hits, while preserving the main result. None of the other six complete inscriptions occurs anywhere in the surviving zodiac series by this test.

When I excluded the isolated inscriptions and compared the small paragraphs, the proposed fold yielded just one shared distinct word across its six pairs in ZL. Two other folds each yielded two. The seven inscriptions also lack the common ending found in the Chinese manual’s list of Persian weekdays. That excludes one very particular format for a list. A chart identifying planets need not name weekdays.

The two labels that first led us here belong to different layers of the diagram. `otolor` sits **beside** a face and also appears on f77v. The proposed Mars inscription in that sector, `yfain`, stands **outside** the face. Nothing here licenses translating the bathing inscription as Mars.

**Where I would look next.** Find a historical diagram with both the same placement of the names and the same two breaks in colour alternation. Then use an independently recognizable second list to predict the readings of several of the seven, with the positions fixed. This is a more demanding target than a resemblance between two wheels.

[Sector tests](https://github.com/LeoStehlik/voynich-notes/blob/main/scripts/sectors.py) · [Results and all placements](https://github.com/LeoStehlik/voynich-notes/blob/main/results/sectors.txt)
