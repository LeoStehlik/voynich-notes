# What if the horoscope was a table of contents?

*Research notebook 26 · 13 December 2026 · A medieval author explains a wheel. We test one way our wheels could work.*

A king has a book full of advice on food, drink and health. He wants to find something in it. The author gives him a horoscope.

The king already knows how to read one.

That is the explanation Ibn Buṭlān gives in his eleventh-century Arabic health book. He likens his columns to the houses of a horoscope. The numbers around the outside of his introductory diagram direct the reader to the material inside. [Dror Weil translates the passage on pp. 233–234](https://pure.mpg.de/rest/items/item_3617652_1/component/file_3617769/content#page=4). This is the work whose later Latin tradition gave us [peas and autumn](https://github.com/LeoStehlik/voynich-notes/blob/main/notes/18-peas.md).

[See the actual contents wheel, figure 2.21](https://dspace.library.uvic.ca/bitstreams/be92cf76-5d30-478e-925c-411b83d2d1f7/download#page=445). This [British Library copy, Or 1347](https://searcharchives.bl.uk/catalog/032-002360258), [shown in the Qatar Digital Library](https://qdl.qa/en/archive/81055/vdc_100000000094.0x000092), dates from 1213. [Zahra S. Kazani, p. 121](https://dspace.library.uvic.ca/bitstreams/be92cf76-5d30-478e-925c-411b83d2d1f7/download#page=131), distinguishes the subject titles in the long spaces, the table numbers and the references around the rim. It would be easy to mistake its subject from the shape of the page.

![A Voynich wheel with 28 radial positions, long and short tubes alternating. Yale, Beinecke MS 408, 69v.](https://collections.library.yale.edu/iiif/2/1006199/772,591,2300,2290/930,/0/default.jpg)

Here is a different wheel. We know that the [lengths of some inscriptions on 69v](https://github.com/LeoStehlik/voynich-notes/blob/main/notes/12-spokes.md) vary with the drawing. Can we take any of them to the back of the book and find an entry?

## Let every caption choose first

Try matching a zodiac caption to the beginning of a passage beside the [marginal stars](https://www.voynich.nu/q20/index.html). If that fails, let it match anywhere in the passage. Even let it run across a line break. Finally, erase spaces and accept the same string buried inside other groups. Whenever two captions compete for the same passage, resolve the conflict in whichever way gives the **largest possible number** of separate destinations. Forget sequence, orientation and which leaves might have moved.

The [proposal](https://github.com/LeoStehlik/voynich-notes/blob/main/notes/24-middle.md#a-test-suggested-by-a-real-medieval-index) was made before this comparison. Each of the two transcriptions, ZL and IT, gives 283 passages of ordinary lines in this part of the book, through 116r.30. Of the 299 zodiac caption positions, I can use 271 in ZL or 295 in IT after setting aside uncertain readings.

- **At the beginning** of a passage, the score is zero in both files.
- **Anywhere as complete groups**, 95 and 94 captions occur at least once. Only 30 and 20 point to a single passage. Even making the most favourable choices, we can give separate destinations to **86 of 271** and **89 of 295**.
- **With spaces erased**, the best possible totals rise to 145 and 139. Unknown groups still break the search. Many of these matches are parts of much longer forms.

Try all 142 radial records, including the ones on 57v and 70r1. From 125 clear inscriptions in ZL or 140 in IT, the best possible match at the beginnings is again zero. Anywhere in the entries, the figures are 10 and 12 as complete groups, or 20 and 26 without spaces. On 69v itself, six of 25 and eight of 28 have distinct destinations using whole groups.

## An example that nearly works

One of the twelve inward inscriptions on [67r1](https://www.voynich.nu/q09/index.html#f67r1) reads `oteey dar`. Among these passages, the two groups together send us to **one** place. Find the passage beginning at [116r.18](https://www.voynich.nu/q20/index.html#f116r). They are on line 22, with two more groups to their right. Both editions agree. What happens when we try the other eleven spokes? None sends us anywhere by the same rule.

Pull the spoke inscriptions apart and individual words are plentiful. In ZL, 157 of the 316 clear word positions across the radial records have a match somewhere. Only 24 single out one passage. That is a poor way to find an entry without another instruction.

A change of paragraph divisions to [Stolfi's 330 passages](https://github.com/LeoStehlik/voynich-notes/blob/main/notes/23-taste.md) produces one hit at a beginning. Both files match `sheol` from Sagittarius at 73v.7 to 108v.45. Counting four little lines set apart on the page as separate extra entries instead raises the first whole-group total from 86 to 87 in ZL. No additional opening appears.

## What survives

I would set aside a directory that repeats the names of most of the entries verbatim. Each way of deciding what constitutes an entry makes that reading difficult. We could still have a few references, headings for entire classes, abbreviated signs, an address expressed in numbers or an index to a different part of the book.

The Arabic book supplies a real reason to ask. It gives no evidence that one manuscript descended from the other. In fact, a search for the full titles of its tables at the beginnings of individual entries could fail for an excellent reason. **The address and the thing at that address are different kinds of information.**

[Counts, individual matches and alternative divisions](https://github.com/LeoStehlik/voynich-notes/blob/main/results/finder.txt) · [Code and independent check on the maximum](https://github.com/LeoStehlik/voynich-notes/blob/main/scripts/finder.py) · [How to repeat the checks](https://github.com/LeoStehlik/voynich-notes#verify-the-saved-runs)
