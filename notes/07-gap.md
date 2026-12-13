# Where the pen stopped

*Research notebook 07 · 13 December 2026 · A prediction from Leo’s first photograph*

Read the groups in this line as shapes. Somewhere among the six spaces a green stem rises through the writing. Can we tell which space it occupies?

**or   aiin   okeody   okol   odaiin   qoky   olaldy**

If we guess from word lengths and the distance along the line, the best guess in our test is after `odaiin`. Give the model the last mark of each group and the first mark of the next. Now it chooses the space after `qoky`. Turn back to the fourth line in the detail.

![The lower paragraph on folio 99v. Beinecke MS 408, Yale University.](https://collections.library.yale.edu/iiif/2/1006247/620,2480,1580,617/1560,/0/default.jpg)

**The stem stands between `qoky` and `olaldy`.** All three readings put the gap there, and all three models incorporating the adjacent marks found it. The next line is an instructive failure. In all three readings they miss the stem. The first example was selected to illustrate the effect after the search.

## The hole on both sides

![Folio 99v, the first three lines near the hole. Beinecke MS 408, Yale University.](https://collections.library.yale.edu/iiif/2/1006247/1295,462,950,485/1040,/0/default.jpg)

Near the top of the original photograph is a dark teardrop. [Turn the parchment over](https://collections.library.yale.edu/catalog/2002046?child_oid=1006246) and the hole is there again, pointing the other way and showing green through it. The [catalogue](https://www.voynich.nu/q19/index.html#f99v) records the hole on both sides. On the photographed side, three lines accommodate the empty area. An interruption can have a physical cause unrelated to what the text says.

The [IVTFF guide, pp. 24–25](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf#page=24) describes special markers for drawing interruptions. In practice the three lines around the hole also carry one. The markup forces a word boundary. People reading the page must make judgements about other boundaries. I used the marked interruptions as targets. They cannot establish where the scribe intended a linguistic division.

## A sign almost disappears for one word

[MarcoP’s 2019 comparison](https://www.voynich.ninja/thread-2945.html) noted a drop in starting `q` after interruptions. [Andrew and Noah Steckley, 2024](https://dspace.ut.ee/items/f57c5030-067e-4872-942f-f9c153e49747) studied how the positions of illustrations affect word frequencies. Here is a narrower way to follow that lead.

On interrupted lines in the ZL reading, take clear groups beginning with `o` or `qo`. Omit the first group on each line. Include both level and vertically offset breaks.

| Position | Starting qo | Total starting o or qo | Percentage with q |
| --- | --- | --- | --- |
| Immediately after the interruption | 23 | 201 | 11.4% |
| One group later | 50 | 130 | 38.5% |
| Elsewhere on these lines | 337 | 890 | 37.9% |

The IT and RF readings give much the same pattern. Consider only groups identical apart from a possible initial `q`, from the same attributed hand and following the same final letter of the preceding group. In the 70 informative positions after gaps in ZL, we see 17 instances of `q` against 37.1 expected if each set of alternatives were randomly distributed within its own comparison group.

Now require the very same panel as well as that spelling and preceding letter. Only 15 informative positions remain. Eight start with `q` against 9.7 expected. That is weak evidence for any systematic alternation within individual words on one page. There is no warrant here for stripping `q` off as a universal prefix.

## Can writing locate a missing drawing?

I hid the position of one recorded interruption on each clear ordinary line with five or more groups and exactly one interruption. The program was told that one existed. I trained it on all other gatherings of leaves, withholding the entire gathering under test each time. The program never saw the pictures. No Voynich sign had a sound assigned to it.

| Method for picking the gap | ZL, 341 lines | IT, 505 lines | RF, 500 lines |
| --- | --- | --- | --- |
| Choose a space at random | 15.5% | 14.2% | 14.8% |
| Approximate position and neighbouring lengths | 34.3% | 36.8% | 36.8% |
| Add the two letters furthest from that space, one from each word | 37.2% | 40.0% | 39.4% |
| Instead add the two letters touching that space | **46.3%** | **47.3%** | **45.8%** |

The spelling at the boundary helps more than the other ends of those same words. Among 120 qualifying lines on which all three readings agree exactly, the position and length method scores 40.8% and the method with adjacent letters 46.7%. A second measure rewards the whole ranking, including close misses. With adjacent letters, the average log score improves over position and length alone in each of the 14 ZL gatherings. Several contain very few eligible lines.

On f99v the ZL reading has five eligible lines crossing the lower stem and finds four correctly. IT and RF each admit six such lines and find three. In the IT reading the system finds only one of the first three gaps by the hole. This is a check on the limits of the method.

**What can we read?** We can sometimes recover a feature of the page from the order of the signs alone. Anyone proposing a simple phonetic reading now has something concrete to explain. A scribe could choose where to stop, abbreviate at a boundary, change the form of a sign, or select a suitable next group. A copying procedure or the way modern readers assign spaces could also contribute. These tests cannot separate all those possibilities. A layout effect is compatible with meaningful writing.

## A small correction to the earlier count

The first spacing study conservatively discarded tokens touched by two uncommon kinds of markup. Six interruptions on f34r have vertically offset writing. Two inline hand assignments occur on f115r. Recognising these special cases gives 6,200 shared forms in place of 6,197. The additional three are `oltchedy`, `ykeedl` and `ysair`.

The earlier proof of at least 1,082 units still verifies on the expanded set. A construction now uses 1,206. Running the greedy lower-bound search afresh finds only 1,081 witnesses, so we keep the stronger verified proof. On fully identical lines the interval becomes 692 to 776. The independent test on the two gatherings still yields 657 of 703, with 608 ambiguous and a mean of 656.1 in the three-letter control.

[Methods](https://github.com/LeoStehlik/voynich-notes/blob/main/README.md) · [Prediction results](https://github.com/LeoStehlik/voynich-notes/blob/main/results/interruptions.txt) · [Second spacing run](https://github.com/LeoStehlik/voynich-notes/blob/main/results/tag-check.txt)
