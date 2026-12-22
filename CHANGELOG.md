# Changelog

Version number is shown in the footer of every page (`APP_VERSION` in each Rashi-*.html). To release: bump `APP_VERSION`, add an entry here, commit, then `git tag vX.Y.Z` and push the tag to both remotes (`origin` and `pages`).

Feedback: the footer "Feedback" link opens a pre-filled GitHub issue at https://github.com/yishairasowsky/chumash_rashi/issues (needs a free GitHub account).

## 1.15.0
- Chayei Sarah, Lech Lecha, Toldot, Vayera, Vayeshev, Vayetze and Vayishlach: questions and answers rewritten to be short, with wrong answers that are clearly wrong and far from each other. Quoted words use the pasuk's vowels, vowels proofread, and a second read fixed 7 questions. Saved progress is kept.
- Vayechi 48:9: fixed garbled vowels in one question.

## 1.14.0
- New parsha: Vayechi (Bereishis 47:28 – 50:26), 160 Rashis, 654 short questions covering every detail, Hebrew and English.

## 1.13.5
- Vayigash: a question on every detail of every Rashi (about 290 questions), with vowels proofread.

## 1.13.4
- Miketz: proofread the vowels and fixed about 45.

## 1.13.3
- Vayigash 47:2: questions on every detail (the five brothers, both opinions, sources).

## 1.13.2
- Vayigash 44:18: more questions on "כמוך כפרעה"; fixed the Midrash question, 45:18 and a vowel on 46:26.
- Miketz 43:33: the goblet question now says all the brothers.

## 1.13.1
- Miketz: fixed questions and choices that the shortening had garbled (43:33, 44:10, 44:16).

## 1.13.0
- Miketz and Vayigash: questions and answers rewritten to be much shorter, with wrong answers that are clearly wrong. Saved progress is kept.
- New `rewrite_brief.py`, `tighten.py`, `quote_vowels.py`.

## 1.12.0
- New parsha: Vayigash (Bereishis 44:18 – 47:27), 98 Rashis, Hebrew and English. Options are one or two words and questions are short.
- Miketz 41:55: the question on what Pharaoh asked the Egyptians had one wrong choice that was also arguably right and a correct choice copied from Rashi. Rewrote the choices.

## 1.11.8
- Fix a vowel in the reworded Bereishis 23:10 question.

## 1.11.7
- Fix: checked the highlighted pasuk words for every question in all parshiyot and corrected about 120 (for example 41:44, where בלעדיך was asked about but אני פרעה was highlighted). Words quoted with single marks are now recognized.
- Bereishis 23:10: the question said Ephron's name is written short; it is the word ישב.

## 1.11.6
- Checked every question in all eight parshiyot. Fixed 10 where a "wrong" answer could fairly be defended, and 2 (Bereishis 14:7 and 28:21) where another pasuk states the answer: that pasuk now shows after answering.

## 1.11.5
- Bereishis 41:26: removed a question whose "wrong" answer quoted another part of the same pasuk as the right one.

## 1.11.4
- Bereishis 41:26: the dream is repeated because the Torah says so (41:32), and Rashi only points there. The question now says so and shows that pasuk with the answer.

## 1.11.3
- Miketz: removed the 12 questions on Rashi's French words (laaz), and dropped the French word from a few answers elsewhere. Saved progress on the other questions is kept.

## 1.11.2
- Cleaner header and footer on every parsha: the verse and point progress sit in one slim header, Back, score and Next in one bottom row, and language, print, feedback and keyboard hints are in the ⋯ menu.

## 1.11.1
- Fix: the highlighted pasuk words now follow the question. Follow-up questions kept the Rashi's heading word highlighted even when they quoted other words (Bereishis 41:16 and others, all parshiyot). A question that quotes no pasuk word still highlights the heading words.

## 1.11.0
- Miketz: a question on every detail of every Rashi (186 → 437 questions). New `gen_details.py`.

## 1.10.0
- New parsha: Miketz (Bereishis 41:1 – 44:17), Hebrew and English.
- New: Miketz practice test, three versions of 18 four-choice questions (`gen_mivchan.py`).

## 1.9.4
- Fix: when a word appears twice in a pasuk, the wrong one could be highlighted (Bereishis 37:18 אתו, 18:25 חלילה לך, 19:17 המלט, and others). Rashis with no highlight or a partly wrong one are fixed too.
- New `check_marks.py` (run before publishing).

## 1.9.3
- Fix: Back and Next now step through every question on a Rashi that has two. Before, Back skipped to the previous Rashi's last question, so its first question could not be reached again.

## 1.9.2
- Vayishlach 34:25: a wrong answer was really Rashi's second explanation; the two questions are now one.

## 1.9.1
- Fix: wrong or garbled vowels in a number of questions and answers (Lech Lecha, Vayera, Vayeshev, Vayishlach).
- Vayishlach 34:16 and 34:25: rewrote questions whose answers were vague or misleading.
- New `check_vowels.py` (run before publishing), and a fix to quote matching in `build_parsha_page.py`.

## 1.9.0
- Footer now shows how many questions are left ("נותרו N שאלות" / "Questions left: N"). Requested by Zev Weiss.

## 1.8.3
- Pasuk font changed to Taamey Frank CLM (Culmus project; GPL with font-embedding exception), hosted in `fonts/`. Cardo remains as fallback. Chosen after feedback from Yossi Zahn that he preferred Taamey Frank CLM or SBL Hebrew.

## 1.8.2
- Pasuk font changed to Cardo (a scholarly font with proper cantillation-mark placement); falls back to Frank Ruhl Libre. Applies to the on-screen pasuk and the printed test. Feedback from Yossi Zahn.

## 1.8.1
- Fix: Vayishlach and Vayeshev now highlight the key phrase in Rashi's text after answering (it was missing).

## 1.8.0
- New parsha: Vayeshev (Bereishis 37:1 – 40:23), same format (Hebrew with niqqud, English version, printable test).

## 1.7.0
- New parsha: Vayishlach (Bereishis 32:4 – 36:43), 168 Rashis, Hebrew with full niqqud plus English version and printable test.

## 1.6.1
- Printable Hebrew test: full niqqud everywhere, including the Rashi headings (dibbur hamaschil), page title, labels (name/date/score), and the answer-key heading. Requested for a young reader.
- Footer (version, feedback, language, print) about 30% larger.

## 1.6.0
- English version of every parsha: footer button switches between עברית and English (remembered). English questions, choices, plain-English explanation of each Rashi, English pasuk and Rashi (Metsudah via Sefaria, CC-BY); layout flips to left-to-right.
- Printable test with answer key: footer "Print test + answer key" (whole parsha or one chapter, in the current language). Questions with lettered choices first, answer key (letter, correct answer, Rashi reference, explanation) on the last pages. Suggested by Yaakov.
- Quote marks: all quotes next to Hebrew now use ״ so opening and closing marks render the same.
- Generated by `add_english.py` (translations are in each page's `EN` constant).

## 1.5.0
- Lech Lecha and Vayera rebuilt to the same standard as Toldot and Vayetze: new Hebrew questions with full niqqud, Hebrew explanation of each Rashi, highlighted key phrases, clean Rashi text (old garbled strings removed). Progress for these two parshiyot restarts because the questions changed.
- Chayei Sarah: Hebrew explanation of each Rashi (the "Rashi's language" button previously showed English).
- Quoted words in questions now take the pasuk's vowels even when the quote drops a prefix letter (e.g. בַּשָּׁנָה quoted as "שָׁנָה") or follows a prefix like בְּ.

## 1.4.8
- Fix: quoted words inside ״ ״ quotes now correctly take the pasuk's vowels (was mis-pairing quotes after רש״י).

## 1.4.7
- Quoted pasuk words in questions/choices now always match the pasuk's vowels, including words inside gershayim quotes (e.g. וְתוֹרֹתָי).

## 1.4.6
- Rashi's box now reserves a share of the window height instead of a fixed size, so the choices stay large on shorter windows.

## 1.4.5
- After answering: choices stay large and Rashi's text gets a fixed, larger box that scrolls only if needed.

## 1.4.4
- After answering, the answer options keep their full size; long Rashi text scrolls inside its box.
- Highlight in Rashi's text now covers every relevant phrase (up to 3), not just one.

## 1.4.3
- Pasuk now uses Frank Ruhl Libre, which stacks etnachta under a vowel correctly; all cantillation marks restored.

## 1.4.2
- Pasuk: restored the cantillation marks that had been removed from many words; only etnachta/yetiv that collide with a below-letter vowel are omitted.

## 1.4.1
- Highlight in Rashi's text is now one continuous block.

## 1.4.0
- Citation now sits inside the Rashi box (more room for Rashi's words, larger font).
- In Rashi's text: dibbur hamaschil in bold, words quoted from the pasuk underlined, and the key phrase that supports the correct answer highlighted.
- Pasuk: a bit more letter/line spacing so trope marks are less crowded against vowels.

## 1.3.5
- Citation line smaller; Rashi's quoted text larger.

## 1.3.4
- Fix: quoted pasuk words lost their vowels in 1.3.2-1.3.3; restored.

## 1.3.3
- Pasuk: also remove yetiv mark that overlapped vowels.

## 1.3.2
- Words quoted in single quotes now take their vowels from the pasuk (e.g. תּוֹמִם).

## 1.3.1
- Pasuk: removed cantillation marks that sat under a vowel and overlapped it.

## 1.3.0
- After answering, Rashi's words are shown directly under the citation (with the Sefaria link); the show/hide button is gone.

## 1.2.0 — 2026-11-15
- After answering, a citation line shows the chapter and verse, the dibbur hamaschil, and a link to that Rashi on Sefaria.

## 1.1.1 — 2026-11-15
- After answering, the screen now shows only the green/red marking on the choices and the 'Rashi's language' button; the separate explanation box was removed.

## 1.1.0 — 2026-11-15
- New: Parshas Vayetze (Bereishis 28:10 – 32:3), 197 Rashis with a Hebrew quiz and niqqud on all questions and choices. Text from Sefaria (public export).
- Fixed: Lech Lecha, Toldot and Chayei Sarah all saved progress under the same browser key and overwrote each other. Each parsha now has its own key (Toldot and Chayei Sarah progress starts fresh).
- New scripts: build_parsha_data.py (source data from the Sefaria export) and build_parsha_page.py (assembles a page from the Toldot template).

## 1.0.1 — 2026-11-15
- Toldot: words quoted from the pasuk in questions and choices now take their niqqud directly from the pasuk (e.g. יָצֹא יָצָא), fixing wrong vowels.

## 1.0.0 — 2026-11-15
- Toldot: all quiz questions and answer choices now have full niqqud.
- Toldot: quiz written directly in natural Hebrew.
- Quotation marks no longer appear flipped in right-to-left text.
- After answering: choices stay visible with green/red marking, followed by a one-line explanation; no more overlapping panels.
- Fixed text shrinking to a tiny size after answering; explanation now scales with the rest of the layout and fits any window height.
- "Show Rashi's language" is now a clear button.
- No auto-advance after answering; use the Next button.
- Added version number and Feedback link in the footer.
