# Could the Voynich script record Chinese sounds?

*Research notebook 03 · 13 December 2026 · Beinecke MS 408*

**Update.** [The markup check in notebook 07](07-gap.md) adds three rare forms to the initial 6,197. On the expanded sample the two-piece bounds are 1,082 to 1,206. The earlier numbers below are preserved so the proof can be reproduced.

Imagine that the scribe hears a word and writes down its sound. A reader who compared only the shapes of the script with Chinese characters would miss the connection entirely. We have a historical example of just such a problem.

## The book that actually did this

In Tabriz, in what is now Iran, a copyist finished an illustrated work on Chinese medicine on 10 December 1313. It includes material from the Chinese pulse text *Mai jue* 脈訣. A reader of the Persian translation could also find Chinese sounds written in Perso-Arabic letters. In a passage on the transcription, [Zhongwei Shen, pp. 600–603](https://cuhk.edu.hk/ics/clrc/yue/36_shen_zhong_wei.pdf#page=2) shows how the spelling captures features of speech. Some distinctions travel poorly. The writing has no systematic set of signs for Chinese tones.

This is the *Tānsūqnāma* compiled under Rashīd al-Dīn in Ilkhanid Iran. See [the dated copy, Ayasofya 3596](https://belleten.gov.tr/tam-metin-pdf/3730/eng#page=1) and [the study of its Chinese-Persian vocabulary](https://www.hssonline.cn/en/article/doi/10.19326/j.cnki.2095-9257.2024.04.016/). It gives us a real mechanism for transmitting older knowledge. No surviving evidence connects that particular volume to the Voynich manuscript.

The idea that the Voynich script might represent a tonal language also has a research history. [Jorge Stolfi discussed Jacques Guy’s suggestion in 1997](https://ic.unicamp.br/~stolfi/voynich/00-EXPORT/97-11-23-tonal/). A test needs to predict a detail we can inspect without assigning arbitrary meanings to marks.

## An experiment with two stars

![The 28 inward inscriptions on folio 69v, at the left of the open foldout. Yale, Beinecke MS 408.](https://collections.library.yale.edu/iiif/2/1006199/739,611,2398,2260/1690,/0/default.jpg)

[The diagram on f69v](https://www.voynich.nu/q10/index.html#f69v) has 28 inward-facing pieces of writing. Suppose those are the names of the 28 traditional Chinese lunar mansions in order. A lunar mansion is a region of sky used to describe the Moon’s position. We do not have to know which spoke comes first.

The [Hong Kong Space Museum’s list](https://hk.space.museum/en/web/spm/resources/teachers-corner/constellations-and-myths/glossary-of-chinese-star-regions-asterisms-and-star-names.html) starts at Horn. Start instead at Wall and move five steps.

**壁 Wall → 奎 Legs → 婁 Bond → 胃 Stomach → 昴 Hairy Head → 畢 Net**

A Chinese rhyme dictionary revised in 1308, the *Menggu Ziyun*, gives Wall and Net the same spelling in ’Phags-pa and the same tone category. See [Andrew West on the dictionary](https://www.babelstone.co.uk/Phags-pa/MengguZiyun.html) and the [collated data, group 169](https://github.com/nk2028/menggu-ziyun-data/blob/9e4bc2d2f80e919929238a70c07f4dd730d86a6f/data.tsv#L1958-L1974). Under a consistent sound spelling, with each full caption giving just the station name or adding the same title, the two strings have to match.

**All 56 placements fail.** There are 28 possible starts and two directions. Reversing the direction checks the same 28 unordered pairs, so these are 28 distinct comparisons. No pair five steps apart is identical in any of three readings. I treated each numbered radial inscription as a unit and allowed both alternatives for ambiguous letters in ZL.

There are genuine repetitions to see. In IT and ZL the records numbered 5 and 29 both read `okeody`. Their short distance around the circle is four steps. Records 14 and 18 both read `okeod`, also four apart. RF reads `okead` where the other two give a third `okeod` in record 27. The conclusion survives that difference. These record numbers start at 4 because records 1 through 3 are circular bands. The letters are EVA, a transcription convention. We cannot pronounce them from their shape.

If a single transcription error is allowed, IT has two close pairs five steps apart, `okeol / okeod` and `ykeydy / ykeody`. A spelling that drops tones makes a second prediction. Rooftop 危 and Stomach 胃 also share their ’Phags-pa form, with different tone categories, in group 228. Neither orientation of either near match fits both predicted pairs with one change allowed per pair. All of these tests assume the full names, conventional sequence and a single spelling system.

## Why an older source matters

In [Baxter and Sagart’s notation for Middle Chinese, pp. 7–8](https://sites.lsa.umich.edu/ocbaxtersagart/wp-content/uploads/sites/1415/2025/03/BaxterSagartOCbyMandarinMC2014-09-20.pdf#page=7), Wall is *pek* and Net is *pjit*. The two syllables differ. A scribe copying older spellings could preserve that difference. An older work dictated again centuries later might instead acquire its new reader’s pronunciation. This is the distinction between copying the look of a text and recording someone reading it aloud.

## A second test on Sagittarius

![The centre of the Sagittarius wheel on f73v. Yale, Beinecke MS 408.](https://collections.library.yale.edu/iiif/2/1006207/1030,1040,1327,1280/780,/0/default.jpg)

The [Chinese Buddhist astronomical text T1299, p. 5](https://dlbs.liberal.ntu.edu.tw/FULLTEXT/sutra/T/T21n1299.pdf#page=5) names Sagittarius 弓宮. The first character means bow, the second is the word used for a zodiacal house. Both have the same sound in the [1308 dictionary tradition, group 27](https://github.com/nk2028/menggu-ziyun-data/blob/9e4bc2d2f80e919929238a70c07f4dd730d86a6f/data.tsv#L280-L284). Both are also *kjuwng* in [Baxter and Sagart’s Middle Chinese transcription, p. 36](https://sites.lsa.umich.edu/ocbaxtersagart/wp-content/uploads/sites/1415/2025/03/BaxterSagartOCbyMandarinMC2014-09-20.pdf#page=36).

We should see a double if the full name is present and occupies one group or two adjacent groups with stable spelling. On [f73v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006207) there is no such double in the clear band or label readings. Our search can find doubles elsewhere. In Cancer record 26, both IT and ZL give `olol` as one word and `chedy chedy` as adjacent words. The picture alone might identify Sagittarius. The author could also use a different name, an abbreviation or an expression embedded inside a longer string.

## How to manufacture a persuasive false reading

Using [Lokesh Chandra’s Sanskrit list, p. 162](https://sanskrit.nic.in/SVimarsha/V3/c14.pdf#page=9), I asked whether a single substitution could write the names of the ten surviving signs. I allowed any clear word in a label or circular band. For a split sign I required it on both wheels. Long and short vowels are distinct. An aspirated consonant such as *th* counts as one unit.

One key in ZL gives **mīna → otal** on Pisces and **mithuna → okedal** on Gemini. Both start with the same mapped *m* and end with the same mapped *na*. No third name fits with them. In fact two is the best possible result even when the key is allowed to change.

Keeping the two split signs in place, I reassigned the other eight names in every possible way. Every one of the 40,320 assignments allowed a key that fitted at least two signs. The attractive pair has no power to distinguish the correct ordering. A comparably restrictive test of ’Phags-pa spellings of the Chinese names with 宮 fitted at most one sign. The [full procedure and controls](https://github.com/LeoStehlik/voynich-notes) preserve the experimental choices.

## A space can change the evidence

I applied a deliberately mechanical spelling rule to [the encoded text of T1299](https://github.com/cbeta-org/xml-p5/blob/7a838f655fbcc8232caccf9c155857e658452779/T/T21/T21n1299.xml). For each Chinese character I used the first available ’Phags-pa reading in the [digital collation](https://github.com/nk2028/menggu-ziyun-data). This illustrates spacing. A linguist reading in context would make different choices for some characters.

Of 14,319 selected character occurrences, 14,242 could be mapped. A space after every syllable produced 566 different written groups. Pairing successive syllables within uninterrupted runs of mapped characters produced 3,773. An odd last syllable stayed on its own. The underlying text and pronunciation choices did not change.

In the Voynich data, two readers agree on 6,197 distinct clear forms at matching records, of which 2,118 occur at least twice. Even using only fully identical, clear records leaves 3,144 distinct forms. The collated Chinese table has 853 distinct syllable spellings and 2,140 spelling-plus-tone combinations. Those counts describe one edited reference. The surviving historical copy has gaps. This comparison makes a rigid one-group-per-syllable reading from that table difficult. It does not impose a universal limit on Chinese or on other languages.

**My reading so far.** Phonetic transcription is historically plausible. The two predicted repetitions fail under the precise assumptions above. A successful key would have to predict fresh material, including the places a sound should recur, without letting us choose a new spelling at each occurrence.
