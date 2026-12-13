# The day that survived a rewrite

*Research notebook 08 · 13 December 2026 · A calendar, a real reader and a test we can grade*

In 849 the Japanese monk Ennin needed an auspicious date to begin work on a mandala. His biography says he chose the eighth day of the fifth lunar month. It was a Sunday, paired with the lunar station Hasta, written 軫. That conjunction made it a *Day of Nectar*, 甘露日.

[Jeffrey Kotyk, section on the seven-day week](https://www.mdpi.com/2077-1444/13/5/458) discusses this episode and its Indian counterpart. My test uses the reported Sunday. I have not independently converted the date to a modern calendar or reconstructed the Moon’s observed position.

## Try to find his date

**First attempt.** Open [the table in the mainland version, Taishō 21, 388a](https://dlbs.liberal.ntu.edu.tw/FULLTEXT/sutra/T/T21n1299.pdf#page=6). Read the fifth entry in the eighth day row. It says 張. This is a different station. The table cycles through 28.

**Second attempt.** Turn to [the instructions at 394c and 395a](https://dlbs.liberal.ntu.edu.tw/FULLTEXT/sutra/T/T21n1299.pdf#page=20). This rule uses 27 stations. Start on day fifteen with the station assigned to the full moon for month five. Move back one station for each preceding day.

| Day | 15 | 14 | 13 | 12 | 11 | 10 | 9 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Station | 箕 | 尾 | 心 | 房 | 氐 | 亢 | 角 | **軫** |

The rule finds the right station. But why should we use the second method? We have another witness.

**Third attempt.** Open [Wakita Bunshō’s 1897 edition of the Japanese version, scan 9](https://upload.wikimedia.org/wikipedia/commons/3/39/NDL817827_%E5%AE%BF%E6%9B%9C%E7%B5%8C_-_%E7%B8%AE%E5%88%B7.pdf#page=9). On the left page, a column of month names runs down the right of the table. It begins with month two and ends with month one. Month five is the fourth row. Continue that row onto [scan 10](https://upload.wikimedia.org/wikipedia/commons/3/39/NDL817827_%E5%AE%BF%E6%9B%9C%E7%B5%8C_-_%E7%B8%AE%E5%88%B7.pdf#page=10). The rightmost column is day eight. The fourth entry is **軫**. Check [scan 19, printed p. 33](https://upload.wikimedia.org/wikipedia/commons/3/39/NDL817827_%E5%AE%BF%E6%9B%9C%E7%B5%8C_-_%E7%B8%AE%E5%88%B7.pdf#page=19) for the corresponding Sunday rule.

A printed book from 1897 thus agrees with the recorded use of a calendar more than a thousand years earlier. The [National Diet Library catalogue](https://ndlsearch.ndl.go.jp/en/books/R100000002-I000000462270) dates the printing. [Kotyk, 2018, p. 40 n. 3 and p. 43](https://nirc.nanzan-u.ac.jp/journal/6/article/1472/pdf/download#page=4) explains why scholars distinguish the Japanese and mainland versions. The printed page is evidence for a textual tradition. There is no suggestion that Ennin possessed this print.

The two calculations within the mainland edition disagree on all 360 slots if we hold the literal month numbers and the day numbers fixed. This is a comparison of the printed numbers, with no attempt to convert calendar systems, insert intercalary months or align real dates. The differences include the month assignments as well as the length of the cycle.

## What stays the same when words move?

The [first list of auspicious combinations, 392c17–20](https://dlbs.liberal.ntu.edu.tw/FULLTEXT/sutra/T/T21n1299.pdf#page=15), gives the station first. Saturday comes third. The [second list, 398b21–26](https://dlbs.liberal.ntu.edu.tw/FULLTEXT/sutra/T/T21n1299.pdf#page=28), puts the weekday first and Saturday last. All seven weekday and station pairs survive. Sunday still goes with 軫. Monday still goes with 畢, the Net of our 28-spoke experiment. The two lists are parts of the same received book. They illustrate a transformation without supplying two independent witnesses.

The latter page is a small Rosetta Stone for its actual subject. It also lists foreign names of the weekdays in Chinese writing. In the column identified as Persian, all seven forms end in 森勿. A column heading, a known order and a systematic repetition constrain one another. We would love to have those three advantages in the Voynich manuscript.

## Could our program recover a genuine sound spelling?

I made a puzzle with a known solution. I assigned each mappable Chinese character a fixed spelling from the [digital collation of the *Menggu Ziyun*](https://github.com/nk2028/menggu-ziyun-data), mechanically taking the first listed reading. I joined the syllables in pairs, keeping any leftover single. I trained the same piece-finding method used for the Voynich experiment on part one of [the Chinese text](https://github.com/cbeta-org/xml-p5/blob/7a838f655fbcc8232caccf9c155857e658452779/T/T21/T21n1299.xml). I then tested distinct strings in part two that it had never seen. This is an artificial encoding. A speaker would sometimes choose other readings.

The method normally permits up to three pieces per group. It has no information about the missing boundaries.

| How I grouped the syllables | New strings | The program could construct | Only one way to split | Of those, exactly right |
| --- | --- | --- | --- | --- |
| In pairs, plus leftovers | 1,459 | 1,371 | 309 | 9 |
| In threes, plus leftovers | 1,664 | 1,481 | 989 | 957 |

Why such a difference? A method allowed three pieces can break one syllable into smaller parts when the actual group has only two syllables. Supply the correct count for the 1,399 full pairs, without altering the learned inventory. Now only 804 admit a reading, but 790 of the 794 unique readings are correct. Independent information about length is powerful. It also leaves 595 strings unexplained.

**An exception worth keeping.** The phrase 甘露日 itself occurs as a three-syllable group. In this experiment the dictionary gives two signs for each character, six in total, in groups 651, 263 and 188. The program offers just one solution, also in three pieces. Its first piece cuts the first syllable in half.

| Six sign positions | Partition |
| --- | --- |
| Known, aligned to the three characters | 12 / 34 / 56 |
| Only split the program found | 1 / 234 / 56 |

A unique answer can be wrong even when we know how many syllables to expect. This is why I would look for the Voynich equivalent of a reader’s dated action, an independent list, or a bilingual gloss. Without one, an impressive reading can be an artefact of choices made in advance.

[Known-answer experiment](https://github.com/LeoStehlik/voynich-notes/blob/main/scripts/known_sounds.py) · [Results and controls](https://github.com/LeoStehlik/voynich-notes/blob/main/results/known-sounds.txt)
