# Research: studywright

Related: [CHANGELOG.md](CHANGELOG.md), [LEARNINGS.md](LEARNINGS.md), [TESTS.md](TESTS.md).

Sources behind references/learning-design.md (Roediger & Karpicke 2006; Dunlosky et al. 2013; Butler, Godbole & Marsh 2013; Rawson & Dunlosky successive relearning; Little & Bjork MC lures). Not yet re-fetched; first refresh should verify each and pull findings from the everscout beat learning-games.

Kapp, The Gamification of Learning and Instruction (2012), second pass 2026-11-20: ch. 4 (rewarded learners later pick easier problems; separate expert and motivator agents) and ch. 10 (feedback delay for experienced players; achievement naming). Feeds the XP-per-minute warning in verify_xp.py, the reward-name lint in sw.py, and two test-first notes in learning-design.md.

Book harvest 2026-11-29: Allen, Getting Things Done for Teens (next-action wording, doing vs done); Newport, How to Become a Straight-A Student (2006), ch. 2 (organize and review in separate sittings); Pink, Drive (2009), ch. 2, 2A (if-then rewards only for routine work), ch. 5 (flow, matched challenge), ch. 6 (homework test: choice, stretch, purpose). Feeds the VAGUE-PRACTICE and NO-WHY-LINE warnings in sw.py and a section in learning-design.md.

Book harvest 2026-11-29 (session 3): Ahrens, How to Take Smart Notes (2017), ch. 9.5 (Cowan 2001's narrower working-memory estimate) and ch. 11.3-11.4 (elaboration vs rote repetition; Kornell and Bjork's interleaved art-style study). Feeds the `elaborate` schema key and its check in sw.py, the Interleaving row citation in learning-design.md, and the WARMUP-OVER-4 warning in `sw.py records`.

Book harvest 2026-12-05: Oakley, A Mind for Numbers (2014), ch. 4 (choosing the method is the interleaving skill; overlearning one type gives diminishing returns), ch. 7 (repeat the hardest step), ch. 16-17 (check units, hard-start-jump-to-easy). Feeds COMPARE-ITEM. Gaps left: LABEL-LEAK (question names its own method), hardest-step retest, skip-and-return when stuck.

Book harvest 2027-01-01: Seale, Thinking Like a Lawyer (2nd ed.), ch. 7 to 10, 13, 16. Feeds the `mend` item and the section on worked answers with a mistake. The book has no trial; the two studies named there do. His tip that test makers put the trick answer at A was counted on the Texas item analysis reports, four-choice items only: 2018 and 2019, 2,025 items, the commonest wrong choice stands at A 0.85 times as often as chance (range 0.79 to 0.92); held out 2021 and 2022, 1,705 items, 0.82 (0.76 to 0.89); 2023 left out, since its tables mix item formats. Two local models (gemma4:26b, qwen3-coder:30b) wrote 12 mend items from the skill text: `check` refused 5 (the right line given again or already standing there), and at least one it passed had the facts wrong, so the check pass by eye stays. Left out: taking the wrong side on purpose against the child (ch. 16), since a vivid false statement can stay.

Book harvest 2027-01-01: Moore, Map It (2017), ch. 6, 7, 9 to 14. Feeds `because` and the recipe for wrong choices. A manual for workplace courses, from practice: no measurements of its own, and not written for children, so the verdict and the reason stay on the card. Kaufman (ed.), The Complexity of Greatness (2013), ch. 8 and 15. Feeds the rule for exact words: 64 against 45 percent of a text kept word for word, by one research team with college students testing its own method; no children.

Book harvest 2027-01-01: Hattie, Visible Learning: The Sequel (2023), ch. 2, 5, 6, 11, 12, 14, 15. Feeds EXPLAIN-BARE in sw.py, the next step on the finish screen and the starting number of the difficulty band. Checked in the book: reasons and remediation far ahead of the bare correct answer in computer teaching (ch. 14, Timmerman and Kruepke 2006); the 85% figure is a learning-rate result (ch. 11, Wilson et al. 2019). The averages mix trials, before-and-after studies and links (ch. 2), so they rank nothing here.

Book harvest 2026-11-29 (batch 2): Carey, How We Learn (2014), ch. 4, 5, 10; Willingham, Why Don't Students Like School (2009), ch. 4, 5, 7; Oakley, Learning How to Learn (2018), ch. 2, 3, 15; Oakley, Rogowsky and Sejnowski, Uncommon Sense Teaching (2021), ch. 3, 4, 6; Hattie, Visible Learning for Teachers (2012), ch. 4, 7. Feeds the FEEDBACK-MIXED-PRAISE warning in sw.py and the retest, sleep, break, learning-style and feedback-level section of learning-design.md.

Book harvest 2026-12-05 (books7): Oakley, Sejnowski and McConville, Learning How to Learn (kids and teens edition, 2018): note to parents (kid metaphors), ch. 1 (picture walk), ch. 2 (two kinds of stuck, break length), ch. 3 (break timer with an alarm), ch. 7 (working-memory metaphor, caution), ch. 8 and 16 (teach-back, rubber duck), ch. 15 (write your own test questions). Feeds the stuck card, break alarm and teach-back card in game.html, the lesson `preview`, `check_stuck_break` and `check_preview` in sw.py, and the copy rule in learning-design.md.

## Search plan

Four tracks; every refresh runs at least one query on each, limited to the time since the last check (`<year>` is the current one).

Subject (what makes practice stick):

- OpenAlex, newest first (add `&api_key=` with a free key; without one a small daily budget runs out and it answers 429): `https://api.openalex.org/works?search=retrieval%20practice%20classroom&sort=publication_date:desc&per-page=25`
- `spacing interleaving middle school trial <year>`; `multiple choice lures feedback learning <year>`

Tooling (what already makes quizzes or schedules them):

- GitHub releases of `open-spaced-repetition/fsrs4anki`; `path:SKILL.md quiz study` on GitHub code search
- `https://registry.modelcontextprotocol.io/v0/servers?search=anki` (and `search=quiz`)

Practice (study games children keep playing):

- `learning game children kept playing design <year>`; `gamification rewards backfire students study <year>`

Testing (is the game right, and does it teach):

- `sw.py check` on a deck with one planted wrong key; a second play a week later against the first score
- `retrieval practice replication <year>`

## Log

### R-20261218-1 · 2026-12-18 · Balancing spacing and repetition for time-constrained learning: Evidence from cued recall in foreign language vocabulary
- Summary: With 1,589 learners and fixed study time, trading spacing for more repetitions improved immediate test scores, especially for hard items. Under tight time budgets, repetition can beat wide spacing. For studywright: when a quiz session is short or a test is imminent, give hard items extra repetitions within the session rather than spreading them thinly.
- Track: subject
- Sources: https://doi.org/10.1037/mac0000304
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b1-keepers.json)

### R-20261219-1 · 2026-12-19 · Happy or redundant? Retrieval practice enhances lasting learning in non-interactive teaching
- Summary: Adding retrieval practice to generative activities improved lasting conceptual knowledge in school students. For studywright: follow any explain-it-yourself quest with a later recall quiz.
- Track: subject
- Sources: https://doi.org/10.1016/j.learninstruc.2026.102462
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b2-keepers.json)
