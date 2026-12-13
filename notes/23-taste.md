# Mica, liquorice and the missing question

*Research notebook 23 · 13 December 2026 · A test of [the prediction at the end of chapter 22](https://github.com/LeoStehlik/voynich-notes/blob/main/notes/22-autumn.md) followed by an exploratory search for a different question*

Imagine we have lost the ability to read a Chinese book. We can tell one entry from another. We can tell when a mark repeats. That is all.

In the first half, look for a mark that occurs **just once, near the beginning**, in as many entries as possible. Near means that it starts in the first quarter. Keep the best mark. Turn to the second half.

It works in **175 of the next 179 entries**. Here are two of the entries in the book, with the mark in the middle. These examples come from the full book.

- 云母　**味**　甘平
- 甘草　**味**　甘平

Read down the columns. The names on the left are different. The central sign never changes in these examples. The next two signs agree. Across the book, the first answer after that central sign is so constrained we could put almost every example into just five piles.

Now give us back the dictionary. The subjects are [mica](https://zybb.njucm.edu.cn/yaocai_info.asp?unid=317) and [liquorice root](https://herbaltcm.sn.polyu.edu.hk/tc/herbal/liquorice-root). The mark is 味, *taste*. The next signs tell us that **both were classified as sweet in flavour and neutral in nature**. Our second pair of peas and autumn is a mineral and a root.

This is the [*Shennong bencao jing*](https://zh.wikisource.org/zh-hans/%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93). Its introduction actually names the five tastes. We never gave that information to the search. It found a position in the text where one of those five was very likely to occur. Someone who could read the book supplied the meanings. These are historical categories.

## One beautiful mistake

Of 358 entries in the February comparison below, 356 contain 味. The sign following its first appearance is bitter in 132, pungent in 93, sweet in 76, salty in 34 and sour in 20. [These five are familiar in the tradition](https://pubmed.ncbi.nlm.nih.gov/19930924/). That accounts for 355 cases. One answer appears to be *taste*.

Look at entry b2.2.025. It begins **五味：味酸温**. The first 味 is part of the name. The next asks about flavour. The answer is sour. With the punctuation removed, the name ran straight into the question. A mark can do two jobs a few millimetres apart.

The combination 甘平 follows the first 味 in 41 entries across all six numbered subject groups. This is how I would recognise a useful discovery in the Voynich. I would want the place where an answer belongs, several things that can go there and a reason two very different pictures might get the same answer.

## A rooster in the Voynich?

[Jorge Stolfi's February paper, especially pages 7–9](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf#page=7), offers a specific possibility. His Chinese rooster entry has an unusually large number of indications for use. A long passage at the foot of [105v](https://collections.library.yale.edu/iiif/2/1006259/full/940,/0/default.jpg) repeats a group of marks at roughly comparable intervals if one allows a shift and variant spellings.

![The final star and seven lines beginning at 105v.32. The star sits between two lines. Beinecke MS 408, Yale.](https://collections.library.yale.edu/iiif/2/1006259/237,2230,2290,704/1460,/0/default.jpg)

Across the books, the common Chinese expression 主治 introducing uses occurs 338 times in 359 entries. The string `daiin` occurs 306 times in 330 Voynich passages, ignoring spaces. **0.94 and 0.93 per entry**. I can see the attraction.

Here is the test. Remove both examples that suggested the identification. Keep the author's own division of the Voynich into passages. How many different passages contain the cue?

- **Chinese 主** occurs in 357 of 358. It occurs just once in 329. The longer **主治** occurs in 318 of 358, just once in 307.
- **Voynich `daiin`** occurs in 165 of 329. It occurs just once in 96. Add `dair` and `laiin` as in the paper and the figure rises to 216 of 329, just once in 115.
- Try adding `kaiin` and `dain`, two more examples mentioned in [later discussion](https://www.voynich.ninja/thread-4746-post-90141.html). Now we get 293 of 329, almost exactly the same percentage as 主治. **Only 74** contain a single occurrence. In 219 the expanded set occurs more than once. We can make one number agree while another gets worse.

The cue also comes in a different place. In 305 of 358 Chinese entries the first 主治 starts in the first quarter. The corresponding counts on the Voynich side are 67 of 329 for `daiin`, 97 for the three forms and 154 for the five.

## Could the transcribers have put the breaks in the wrong place?

I changed the divisions and the readings. In six combinations of ZL or IT spelling with three choices of paragraph breaks, between 49.5% and 54.3% of passages contained `daiin`. I also repeated the previous chapter's test of order with the unstarred bottom of 116r removed and the new breaks. In the middle of passages agreement ranged from 47% to 51% after rounding.

Then I let the proposed interpretation choose its own breaks. Any run of consecutive whole lines on a single page could count as an entry. Skip as many awkward lines as you want. Two entries may never use the same line.

In Chinese, **295 of 358** entries have exactly one 主治 and it comes early. To reach the same proportion in 329 passages we would need **272**. The best possible grouping gives at most **142** for `daiin` and **184** for the three spellings. Even the best of the 16 ways to keep `daiin` and add any of the four other spellings gets only **207**. This calculation assumes a fixed menu of spellings, that every hit counts and that there are about as many entries as the paper proposes. The count can change if entries begin in the middle of a line or one spelling carries several meanings.

Stolfi has investigated other pairs of entries and [weighted sets of spellings](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/work/Notes/077/bencao_starps_standard_bipatterns.py). My five-form example is a deliberately simple extension. I have tested the prediction of a stable repeated cue suggested by the February paper. This leaves its other arguments, including the paragraph lengths, to be assessed separately.

## What did the dictionary-free search find in the Voynich?

Give it the same task as the one that recovered 味. The best individual transcription character in the first half is `p`. It occurs just once and early in **33 of the next 165** passages. The best two-character string, `pc`, manages **35 of 165**. The Chinese two-character winner is 主治, **144 of 179**. A Chinese character and a Voynich transcription character are very different units. Searching Voynich strings out to eight characters gave no similarly reliable winner. The preference of tall `p` and `f` forms for the start of paragraphs was [already well known](https://ceur-ws.org/Vol-3313/paper12.pdf#page=1).

I would set aside the proposed reading of `daiin` as a dependable introduction to uses. That conclusion is narrower than a judgment about where the book's knowledge came from. A teacher could take a classification from an older work, change the examples, or demonstrate it with drawings. There need be no word-for-word survival. It is also possible that a reader's first question in the Voynich was supplied by the picture.

## Check the records

I used the author's [25 February Chinese file](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/work/Notes/077/by-hand/bencao-fu-chu-clean.ivp), [later Chinese file](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/work/Notes/077/bencao/res/bencao-fu-ch-par.ivt), [Voynich passages](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/work/Notes/077/res/starps-fu-ec-par.ivt) and [Voynich lines](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/work/Notes/077/res/starps-fu-ec-lin.ivt). The numbers refer to edited digital texts. The first file reproduces the book totals, the 92-character rooster entry and its seven 主. It has five instances of 主治 in that entry where the paper gives six. It postdates the paper. I cannot guarantee identical files. In the revised 366-entry version the rooster has eight 主. Excluding it, 365 of 365 entries contain 主 and 302 contain 主治. The two versions have a shared history.

The tests omit b1.4.096 and 105v.32–38, except for the rerun of chapter 22, which retains the latter. The search for other cues, extra spellings and the most favourable breaks are exploratory. First-half selection with second-half evaluation illustrates a method on already familiar data. I knew the book's subject. No dictionary, translation or name was supplied to the ranking algorithm.

[Results](https://github.com/LeoStehlik/voynich-notes/blob/main/results/cues.txt) · [Derived table](https://github.com/LeoStehlik/voynich-notes/blob/main/results/cues.csv) · [Source checks and search](https://github.com/LeoStehlik/voynich-notes/blob/main/scripts/cue_source.py) · [Comparisons and proof of the bound](https://github.com/LeoStehlik/voynich-notes/blob/main/scripts/cues.py)
