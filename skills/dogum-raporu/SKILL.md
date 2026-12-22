---
name: dogum-raporu
description: Builds a long, personal birth report in Turkish as a web page. Compares 12 traditions (Western and Vedic astrology, ebced/yıldızname, numerology, BaZi, Zi Wei, Human Design, Maya, tarot and more). Use for "doğum raporu", "doğum haritası", "yıldızname", "ebced" or "beni tanıt".
---
All charts are calculated by the scripts. You write the reading. Nothing has to be installed: Python 3.9 or later and its standard library are enough.

1. Ask in one short Turkish message for: full birth date, birth time (and how sure they are), town and province, first name as they use it, and mother's first name if they want yıldızname. A missing time or mother's name is fine. If the report is about someone else, ask whether that person is happy with it.
2. Work out the coordinates and the IANA time zone of the birthplace. Write both first names in Arabic script; pass every plausible spelling of an uncertain one, separated by `|`.
3. Run `scripts/chart.py` with the options in its docstring. Write files to your working or output folder, never into the skill folder.
   - Time known: `--birth 1990-05-17T14:20 --margin 5`. "Around nine" means `--margin 30`.
   - Time unknown: `--birth 1990-05-17`. Never guess an hour. The script then keeps only what holds all day and lists the rest in `belirsiz`. Do not mention a rising sign, houses, Zi Wei or anything else that is missing from the data, and present a `belirsiz` item as open ("Ay'ın Oğlak ya da Kova").
   Never calculate a position, abjad value or pillar yourself.
4. Read the whole data file and `scripts/meanings.py`. `derin` holds ten gods, navamsa, karakas, Nine Star Ki, Gene Keys, element balance, moon phase and rarity. Ignore `navamsa_yukselen` when `navamsa_yukselen_sinira_derece` is under 0.5 or the birth minute is not certain.
5. Write `reading.json` next to the data file. Read `references/example.md` first for the voice and depth expected. Keys: `giris`; `profil` (9 to 11 chapters of `baslik` and `metin`, a list of paragraphs); `tavsiye` (`baslik`, `metin` list, `liste` of `[label, text]`, `son`, a list of paragraphs); `sistemler` (one entry per system: `ad`, `nedir`, `maddeler`, `kiyas`); `surpriz` (strings); `takvim` (`[when, text]`); `sorular` (questions to ask a friend).

   `profil` opens the report and is the part people read for pleasure: 1,000 words or more. Chapters: the core, how others see them against how they are at home, how the mind works, held-back feelings, what drives them, what they shrink from, contradictions, as friend and family, best and worst state, the course of life. Combine at least two systems in every chapter and name what the combination means, rather than listing symbols. Write it as one flowing portrait that weaves the systems together ("Numerolojiye göre ..., bu yüzden ..."). Start with what most systems share, then the contrasts, and resolve each contrast into one picture of the person.

   `tavsiye` covers work and suitable professions, partner and relationship, private life with family and friends, and money. Name for each field the symbols behind it and put the best supported first. Go deep: for work, include the kind of manager, employed or independent, and the main risk; for partner, how they love, a portrait of who suits them, how to recognise that person, whom to be careful with, what happens in an argument; for money, earning, spending, sharing, saving as habits and never as investment advice; and a last section on growth with one small thing to try. Look for the same message in three separate systems and say so when it is there. Derive it from the charts, not from what you know about the person. Keep partner advice free of gender assumptions, and never tell anyone to choose or leave a person, a job or an investment because of a chart.

   `sistemler` comes after these. Cover every system in detail, 8 to 12 cards: Batı astrolojisi, Sabit yıldızlar, Ebced ve yıldızname, Numeroloji, BaZi, Vedik astroloji, Zi Wei Dou Shu, Human Design, Maya takvimi, Tarot doğum kartı, Gene Keys, Dokuz Yıldız Ki. Skip a card that has no data. `nedir` says in plain words what the system looks at. Each entry in `maddeler` covers one symbol:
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

If the person is under 18, leave out partner and money advice and write about friendship, school and interests instead.
The data and the report are personal. Do not publish them, upload them or save them to memory unless the person asks.

For maintainers: `tests/test_engine.py` runs offline, `tests/check_horizons.py` online. After changing `meanings.py` run `scripts/compare.py`, which rebuilds the random baseline.
