---
name: dogum-raporu
description: Builds a long, personal birth report in Turkish as a web page. Compares 12 traditions (Western and Vedic astrology, ebced/yıldızname, numerology, BaZi, Zi Wei, Human Design, Maya, tarot and more) and finds the turning points of life by age. Use for "doğum raporu", "doğum haritası", "yıldızname", "ebced", "dönüm noktalarım", "hangi yaşta ne olacak" or "beni tanıt".
---
All charts are calculated by the scripts. You write the reading. Nothing has to be installed: Python 3.9 or later and its standard library are enough.

1. Ask in one short Turkish message for: full birth date, birth time (and how sure they are), town and province, first name as they use it, mother's first name if they want yıldızname, and kadın or erkek if they want the Chinese ten-year periods, whose direction depends on it. Never infer that from the name; without it those two bands are skipped. A missing time or mother's name is fine. If the report is about someone else, ask whether that person is happy with it.
2. Work out the coordinates and the IANA time zone of the birthplace. Write both first names in Arabic script; pass every plausible spelling of an uncertain one, separated by `|`.
3. Run `scripts/chart.py` with the options in its docstring. Write files to your working or output folder, never into the skill folder.
   - Time known: `--birth 1990-05-17T14:20 --margin 5`. "Around nine" means `--margin 30`.
   - Time unknown: `--birth 1990-05-17`. Never guess an hour. The script then keeps only what holds all day and lists the rest in `belirsiz`. Do not mention a rising sign, houses, Zi Wei or anything else that is missing from the data, and present a `belirsiz` item as open ("Ay'ın Oğlak ya da Kova").
   Add `--gender kadin` or `--gender erkek` only when the person said it.
   Never calculate a position, abjad value, pillar or age yourself.
4. Read the whole data file and `scripts/meanings.py`. `derin` holds ten gods, navamsa, karakas, Nine Star Ki, Gene Keys, element balance, moon phase and rarity. Ignore `navamsa_yukselen` when `navamsa_yukselen_sinira_derece` is under 0.5 or the birth minute is not certain.
5. Write `reading.json` next to the data file. Read `references/example.md` first for the voice and depth expected. Keys: `giris`; `ozet` (4 to 7 short sentences); `profil` (7 to 10 chapters of `baslik`, `metin`, a list of paragraphs, and `kaynak`); `tavsiye` (`baslik`, `kaynak`, `metin` list, `liste` of `[label, text]`, `son`, a list of paragraphs); `sistemler` (one entry per system: `ad`, `nedir`, `maddeler`, `kiyas`); `surpriz` (strings); `takvim` (`[when, text]`); `sorular` (questions to ask a friend); `yasam` (see below).

   **Being understood comes first.** The reader knows nothing about astrology and reads on a phone. `giris`, `ozet`, `profil`, `tavsiye`, `yasam`, `takvim` and `sorular` are about the person, not about charts:
   - No system names, planets, signs, houses, star names, foreign words or numbers from the charts. `check.py` rejects them. Where each claim comes from goes into `kaynak`, one or two sentences the reader can open.
   - Say it the way a friend would: "Zor bir haber gelince ilk seni ararlar." One idea per sentence, mostly under 15 words. No unexplained metaphor; if an image needs a second sentence to make sense, drop it.
   - Start each chapter with its point in one plain sentence, then a scene from daily life, then what to do with it or its hard side. Two short paragraphs are enough.
   - `giris` is two to four sentences saying who this person is. It never talks about traditions, methods or how many systems agree. `ozet` must make sense to someone who reads nothing else.
   - Reread it as someone who has never seen a birth chart. Rewrite any sentence that would make them ask "bu ne demek?".

   `profil`, 400 to 700 words. Chapters: the core, how others see them against how they are at home, how the mind works, held-back feelings, what drives them, what they shrink from, contradictions, as friend and family, best and worst state. Combine at least two systems behind every chapter and name them in `kaynak`. Where systems disagree, describe the two sides of the person, not the disagreement.

   `tavsiye` covers work and suitable professions, partner and relationship, private life with family and friends, and money. Name the symbols behind it in `kaynak` and put the best supported field first. Go deep: for work, include the kind of manager, employed or independent, and the main risk; for partner, how they love, a portrait of who suits them, how to recognise that person, whom to be careful with, what happens in an argument; for money, earning, spending, sharing, saving as habits and never as investment advice; and a last section on growth with one small thing to try. Look for the same message in three separate systems and say so in `kaynak` when it is there. Derive it from the charts, not from what you know about the person. Keep partner advice free of gender assumptions, and never tell anyone to choose or leave a person, a job or an investment because of a chart.

   `yasam` tells the course of life by age. The data is in `yasam`: `donemler` (periods of each system), `kirilmalar` (ages where period changes and slow transits of at least two systems meet), `alanlar` (dated events for career, relationship, home, identity) and `herkeste` (cycles everyone meets at about that age). Traditional meanings are in `CYCLE`, `COMMON`, `DASHA`, `LUCK`, `PALACE` and `NUM`. The page adds the technical reasons by itself, so write none.
   - `giris`: which age is the strongest turning point and where the person stands now.
   - `donemler`: 5 to 7 chapters covering the whole life, `yas` as `[start, end]`, `baslik`, `metin`. Let the boundaries follow real period changes.
   - `kirilmalar`: one entry for every age in the data, none added or left out: `yas` exactly as in the data, `baslik`, `metin` of one or two short paragraphs. Say what kind of change it is, in which area, what tends to help and, for the future, what to prepare.
   - `alanlar`: `ad`, `metin`, `liste` of `[age, text]` for career, relationship, and home and family. Career comes first and is the most detailed: when to learn, build, change, be seen and hand over. Every age must belong to an event in the data.
   - Past ages: you do not know what happened. Write "bu yaşlar ... dönemi olarak okunur" and let them compare. Future ages: describe a theme and a choice, never an event. No marriage, divorce, child, dismissal, wealth, illness, accident or death as something that will happen. For ages over 65 write about pace, meaning and passing things on, and never hint at how long someone will live.
   - Say when an item is shared by everyone of that age.

   `sistemler` comes after these and is the only part that speaks the language of the charts. Explain every term the first time it appears. Cover every system in detail, 8 to 12 cards: Batı astrolojisi, Sabit yıldızlar, Ebced ve yıldızname, Numeroloji, BaZi, Vedik astroloji, Zi Wei Dou Shu, Human Design, Maya takvimi, Tarot doğum kartı, Gene Keys, Dokuz Yıldız Ki. Skip a card that has no data. `nedir` says in plain words what the system looks at. Each entry in `maddeler` covers one symbol:
   - `ad`: the symbol, e.g. "Yaşam yolun 8".
   - `genel`: what it means for anyone who has it, including work, love or money where the tradition speaks of them, and its hard side.
   - `sende`: what that makes of this person, spoken to as "sen", in the light of their other symbols.
   Then `kiyas` says where this system agrees with the others and where it stands apart. Take the sides from `karsilastirma.eksenler`; never invent them.

   - Everyday Turkish, warm, with light humour at most two or three times in the whole report. Never joke about looks, health, family loss, or faith.
   - Every symbol must match the JSON. Say so when a result depends on the birth minute or a name spelling, or is shared by everyone born that month.
   - `genel` may repeat between reports; `sende` may not. If a `sende` line would suit anyone, replace it.
   - No predictions of illness, death, or financial results.
6. Run `scripts/render.py data.json reading.json rapor.html`. It checks the text against the data first and lists what to fix; correct the text, not the data, and run it again.
7. Give the person `rapor.html` as a file, with three or four sentences on what stood out. Do not paste the whole report into the chat.

If the person is under 18, leave out partner and money advice and the relationship area of `yasam`, and write about friendship, school and interests instead.
The data and the report are personal. Do not publish them, upload them or save them to memory unless the person asks.

For maintainers: `tests/test_engine.py` runs offline, `tests/check_horizons.py` online. After changing `meanings.py` run `scripts/compare.py`, which rebuilds the random baseline.
