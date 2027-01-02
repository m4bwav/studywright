---
name: studywright
description: "Turn a student's worksheets, notes or study guide (photos, PDFs or text) into a playable study game: one offline HTML page that quizzes every item on the sheet, says right or wrong and why after each answer, brings misses back until mastered, and adds game elements (XP, levels, streaks, a three.js tower that grows with right answers, end-of-game review list). Use on 'make a study guide game', 'quiz my kid on this worksheet', 'turn these notes into a practice test', 'study game for the science test', 'flashcard game from this'. Also 'refresh studywright'. Not for grading finished work or for designing a commercial game (ludowright). The open-world study RPG that grew out of this plugin is its own game, studyquest, and is not built here."
license: MIT
metadata:
  version: "0.33.0"
---

# studywright

You make study games that teach, not just test. Read [evergreen.json](evergreen.json) with this file; if today is past `next_due`, say so in one line, do the task, then refresh against [RESEARCH.md](RESEARCH.md).

The engines are [templates/game.html](templates/game.html) (quest: a queue of questions) and [templates/lesson.html](templates/lesson.html) (teach a method, `mode: "lesson"`); `SW build` fills the right one and injects [templates/kit.js](templates/kit.js) (the one hero drawing routine, the hero builder and the notes prompt) into both, so a hero looks the same in every game. `SW` means `python "<this folder>/scripts/sw.py"`. Run it; do not read it.

## Steps

1. **Read the sheets.** Photos are often rotated: read every blank, table row and example. Where the student filled blanks in, use them only as hints; work out the correct answer yourself and note any the student got wrong (tell the parent). Where a printed word is illegible, infer from the subject and record the guess in the project log.
2. **Write one deck per test** as JSON in the user's project, `decks/<slug>.json` (format below; a full example is [decks/sample-states-of-matter.json](decks/sample-states-of-matter.json)). Coverage rules:
   - every blank, every table row and every worked example becomes at least one question; key ideas get two (one recall, one apply/why);
   - mix `mc` and `type` (typed recall is stronger practice; keep typed answers to one or two words and list spelling variants in `accept`);
   - wrong choices must be plausible misconceptions (e.g. "organisms choose to change"), not jokes: write each one from a mistake a student really makes. `because` is a list beside `choices` with what the game tells the student who picks that choice, null for the right one: `"choices":["It froze","It melted","It condensed"],"answer":1,"because":["Freezing needs cold, and the car was hot.",null,"Condensing starts from a gas, and your chocolate was solid."]`. Speak to the student about the thing, never about "the student";
   - no false premise: a stem or a lure's setup never asserts something false as given; praise effort or the fix, never traits (`check` warns on "smart", "genius"; `sw.py names` lints feat, badge and title names too);
   - AI-written questions get a check pass against the sheet before the child plays (answers right, lures wrong for a reason);
   - every question has `explain`: why the right answer is right, in one or two sentences a 12-year-old reads easily, never only the answer again (EXPLAIN-BARE); for classify-the-row questions, name the criterion that decides it;
   - a topic with a method (equations, unit changes, a proof, a cycle) gets one `"type": "mend"` item: a worked answer with one mistake, which the student finds and then mends; take the mistake from this student's own wrong answers first (format under Deck format);
   - optional `review`: a short label for the end-of-game review list;
   - 15 to 25 questions per test; group by `topic` using the sheet's own headings. A unit covering two or more handouts, or a parent asking for 40+ items, goes to studyquest as a world deck (up to 9 regions of 20), not one long quest;
   - length clue: the right choice must not be the longest one most of the time. Write wrong choices as full, believable misconceptions about as long as the answer (seen 2026-11-15: 41 of 103 first-draft items gave it away);
   - requests the engine has no kind for: "flashcards" = typed recall of the definition plus an mc variant; "short answer with rubric" = rubric and model answer on the signpost or intro, then mc items asking which answer earns full points and what a partial answer is missing; "difficulty tiers" = per-question `tier` 1-3 (studyquest validates it); spiral review = topic "Review: ..." plus `src` (id of the earlier deck);
   - material the class has not taught yet (stretch) goes in its own clearly labeled topic or region ("not from class yet") that no key or score depends on; never present it as the sheet's content;
   - the student's own written answers are hints only: a half-right one (e.g. "an adaptation is a mutation") becomes a "best fix" item, without the child's name.
3. **Build and check**: `SW build decks/<slug>.json games/<slug>.html`. Fix every ERROR.
4. **Play it through** in a browser (serve `games/` on 127.0.0.1 if file:// is blocked; port 8765 may be refused on Windows, use 18765): answer some wrong, confirm the miss returns and the end screen lists it with its answer.
5. **Follow-up tests.** Before writing one, read `records/INDEX.md` and the linked records (run `SW records` first to file new downloads). Write a new deck with `"follows": "<old id>"` that re-tests every first-try miss at least twice in NEW scenarios (apply it, not recall the sheet's wording), plus a few items the student got right as a check, plus a sample from every earlier deck in the unit (cumulative, not only the last deck).
6. Hand over each game so the parent never has to select text: put its URL (`file:///D:/path/to/games/<slug>.html`, forward slashes, spaces as %20) on the clipboard yourself (`Set-Clipboard '<url>'` on Windows, `pbcopy` on macOS, `xclip -sel c` on Linux) and say "the link is on your clipboard, paste it into the browser"; also give a clickable markdown link and the URL on a line of its own in a code span. A code span alone failed (2026-11-12): in the VS Code chat panel a long path wraps and cannot be selected and copied. The pages work offline (three.js is optional, the quiz runs without it).

## Deck format

```json
{"id":"slug","title":"Game name","subject":"Class: unit","accent":"#4cc9f0","intro":"one line",
 "questions":[
  {"topic":"Vocabulary","q":"Fitness is the ability to survive and ______.","type":"type","accept":["reproduce","reproduction"],"explain":"..."},
  {"topic":"People","q":"Moses Austin: filibuster or not?","choices":["Filibuster","Not a filibuster"],"answer":1,"because":["he brought settlers too, but filibusters never asked Spain first.",null],"explain":"...","review":"Austin asked permission"}]}
```

Optional deck keys: `realm` (history, biology, math, science, words or quest; guessed from the subject if missing: each subject is a themed 3D world and every question opens with a challenge the hero overcomes), per-question `scene`/`win`/`lose` (custom challenge text; `{h}` = hero name, `{t}` = topic), `variants` (list of rewordings of the same idea, each a full mc or type item; a miss comes back in the next wording), `steps` (2-3 smaller sub-questions asked right after the first miss, before the full question returns; use them for every key idea), `foe` (emoji shown in the scene), `practice` (one line shown on the title screen: what this run practices, worded as a next action naming the skill and the form, "convert fractions to decimals, two digits, typed" not "practice math"; `check` warns VAGUE-PRACTICE; `intro` or `practice` also says in one line why it matters, `check` warns NO-WHY-LINE), `stat` (the hero study area this deck trains; default is the subject before the colon), `objectives` (the sheet's learning goals; tag questions with `objective` and `check` fails on a goal with no question) `follows` (id of the deck this one re-tests), `mis` (tag of the misconception the lures catch: re-use each tag in 3+ items in new settings, `check` warns MISCONCEPTION-ONCE), `pair` (same id on two items that look alike but need different rules, or look different but share one; 20+ item math or science decks need one), `why` (an mc follow-up `{q, choices, answer, explain}` asked after a right pick: the real reason plus two misconception reasons; mastered only when both are right, a wrong reason goes in the record as a lucky guess; `check` warns KEY-NO-WHY on a topic of 5+ items with none), `standards` (the state or national standard codes the deck covers, as text like `"7.13(D), 7.2(E)"` or a list; a question's own `standards` replaces the deck's; the game ignores it, a grade tracker copies it onto skills; `check` fails an empty, malformed or repeated code, warns STANDARDS-PARTIAL when only some questions are coded, and prints `standards: N codes, covered/total`), `session` (questions a day before the game shows a calm stop card, 5 to 200, about 30 is an hour; counted per calendar day across every studywright game in the browser, misses included, step questions not; only before a new question, never mid-boss; the child may stop and save or keep going; off when absent; `node scripts/verify_session.js GAME.html` prints where it stops), `elaborate` (one line: why or how the right answer connects to something the student already knows, shown after a correct answer on a concept or rule item; distinct from `hook`, which is a mnemonic shown after a miss on a bare fact; `check` fails a non-string or empty value). Science decks get predict items ("What will happen if...?") before the reason shows. Before writing items, read references/learning-design.md (which question form fits which kind of content, the multiple-choice checklist, failures to avoid); `check` prints WARN lines for length clues and all/none of the above.

Word cards: an optional deck `glossary` list, `[{"term":"particle","def":"original wording","plain":"easier words","aliases":["bit"]}]`, marks those words wherever they appear in the game's text (longest phrase up to 4 words; a plural finds the singular). Hover, tap or focus a marked word for a small card; a corner button lets the reader switch between "Plain, easier to read" (default) and "Original, as written", remembered per browser. `check` fails an entry with no `plain` or `def`, and warns when `plain` is longer than `def` or a term is listed twice. Never gloss a word that is itself an answer.
Cross-deck: `check` also warns when a term glossed in another deck in the same folder appears in this deck's text but not in its glossary, naming that deck.

A deck with 2 or more topics needs one question that asks which idea fits or how two differ; `check` warns COMPARE-ITEM otherwise (mark it `"compare": true` when the wording does not show it).

Mistake kinds: an optional per-question `kinds` list, parallel to `choices`, names what each wrong choice shows: `concept` (does not know the idea), `procedure` (knows it, wrong step), `misread` (did not read the question right) or `slip` (knew it, careless); `null` for the right answer or an untagged choice. The finish screen groups first-try misses by kind when present, and the record carries `kind` on each miss. Absent is silent; `check` fails only a malformed list. Tag a choice only when the wrong answer clearly points to one kind.

Mend items: `{"type":"mend","q":"Jo solved 2x + 8 = 20. Which line is the first wrong one?","lines":["2x + 8 = 20","2x = 10","x = 5"],"wrong":1,"fix":["2x = 12"],"explain":"20 minus 8 is 12, not 10."}`. Write it as the student would have: the first line is the problem as given, one line goes wrong, and every line after it follows from the mistake to a wrong result (2x = 10 gives x = 5). The right line stands nowhere in `lines`. `wrong` counts from 0 and names the first line that went wrong; `fix` lists the texts that count as the right line, or is `{"choices":[...],"answer":0}` for a sentence. The lines stay in order, and the item is mastered only when it is mended too. A whole item only, not a variant or a step.

Typed figures are read strictly: a wrong digit, sign, decimal point, operator or short unit is a miss (`-5` is not `5`, `12 mm` is not `12 cm`), while spaces, `°`, `$`, `%`, commas and a plus in front do not matter (`12cm`, `½`, `≥` and `×` are understood). Words still take a small typo.

Come back to this: every main question (not a step, a why follow-up or the boss) shows a skip button once per run. The item moves 3 places later (last if fewer remain), is not a miss, keeps the streak, and must still be answered before the run ends; the record lists `deferred`. Source: the Hard Start advice in Oakley and Schewe, Learn Like a Pro (move to an easier item when stuck, come back later).

`type` defaults to `mc`; choices are shuffled at play time, `answer` indexes the list as written.

Every main question should carry at least one `variant`; key ideas also get `steps`. The engine locks Next for 3 seconds after each answer so the reason gets read, shows a scene of the hero against the foe (gold, loot and hearts on a right answer; damage or dropped gold on a miss; fainting only sends the hero back to camp), and the hero builder (class, weapon, skin, hair, outfit, pet) draws a unique hero with an inventory.

## Lesson mode (teach a new method)

A deck with `"mode": "lesson"` builds from `templates/lesson.html`: worked example, then faded steps, then solo, with generated numbers, named slips and a path map; its `intro` names both what doing looks like (the next step the child takes) and what done looks like (the mastery bar that ends the lesson); it needs `skills`, `map` (stages naming an encounter kind), `contexts`, `gold` and optional `banned_hashes`. Example: `decks/sample-mean-absolute-deviation.json`. Before handing it over run `node scripts/verify_lesson.js games/<slug>.html 3000 [banned-sets.json]` and `python scripts/verify_routes.py <deck>`.

## The open-world game moved out

World mode (open world, shared land, keys, merchants, `order` questions and pictures) left this plugin on 2026-11-12 and lives on as the game studyquest. `SW check` rejects a deck with `"mode": "world"`. To send a deck there (a parent asks for a map, a tower or 40+ items), write and check it here as a quest deck, then `SW toworld decks/<slug>.json <studyquest>/decks/<slug>.json [--hall-name "Tower of X"] [--hall-topic T]`: one region per topic, the last topic (or `--hall-topic`) in a walled hall that is the tower. Then rename regions, pick biomes, write signposts from the sheet, turn timelines into `order` items, and run studyquest's `sq.py check`, `build`, `reach_test.py <slug>` and `sq.py tour <slug>`. What that build taught about learning games is kept in [references/learning-design.md](references/learning-design.md).

## Session length, overlearning and follow-up decks

- Break card: set deck `break_every` (answered questions between breaks, 5 to 60; about 15 for a 7th grader, 5 for young children) and optionally `break_minutes` (1 to 15, default 5). The card counts the break down and rings an alarm at the end, since coming back is the hard part; the record lists each break and whether it ended early. `session` stays the day's stop card. Oakley and Schewe, Learn Like a Pro, give 25-minute blocks for older learners; 15 is our scale-down for a 12-year-old, not the book's number.
- Stuck card (quest mode, always on): after a skip or a second miss of the same item, once per item per run, the game asks "Did the example on your sheet make sense?" Yes means understood but cannot apply: a timed break. No means never understood: a re-teach card with the per-question `reteach` line (optional, one concrete picture in kid words), the explain and hook, and "go back to the example or ask a grown-up". Logged as `stuck` in the record (Oakley, Sejnowski and McConville, Learning How to Learn, ch. 2).
- End of every quest: a teach-back card (explain it to a grown-up or a rubber duck; the grown-up taps yes or not today) and a box for the child's own likely test question. Both land in the record (`teach_back`, `my_question`) and the notes prompt; put the child's question into the next deck (Learning How to Learn, ch. 8, 15, 16).
- Lesson decks may carry `preview`: `{"seconds": 90, "look": [what to spot: titles, pictures, bold words], "question": one end question to try first}`. It shows a one-to-two-minute picture walk before the map; the record keeps `preview_seconds` (Learning How to Learn, ch. 1, 3).
- Overlearning rule (our proposal; Learn Like a Pro says to push a comfortable item's next repetition further out instead of repeating it now, but gives no number): an item answered right on the first try in two separate sessions (two filed records) is not repeated in the same run of the next deck. Keep it once, or drop it to the next rung of the retest ladder in references/learning-design.md (1-2 days, a week, a month).
- Hardest-step retest: when writing a follow-up deck from records, an item missed on the first try that has `steps` gets its failed step (the step whose tries in the record show a miss) as its own question, early in the deck, before the whole item. Retest the hard part, not the easy parts again (Oakley, Rogowsky and Sejnowski, Uncommon Sense Teaching: reteach the point that tripped students up).

## Learning design (why the engine works this way)

See [references/learning-design.md](references/learning-design.md). In short: retrieval practice beats rereading; feedback right after each answer with the reason; misses come back a few items later (spacing) until answered right (mastery); no lives or game over, so a miss costs only the streak; rewards follow correct effort (XP, streak gold, tower) and never block learning. A persistent hero (class, levels, feats, study areas that rise by use and by training picks) carries across games; feats only add XP or one strike-out hint, never skip questions.

## Paper trail: a log and a notes prompt from every play

Every finished game, in every mode, produces two things, and a new mode is not done until it does both:

1. **A log**: it downloads `studywright-<deck>-<time>.json` (hero snapshot, score, each first-try miss with what was typed, what was not reached, time, route).
2. **A notes prompt**: the finish screen shows a ready prompt with a copy button (`Kit.notesHtml`). It carries the results in plain text and tells the agent to file the log and update the notes. The parent pastes it into any AI session.

When you receive that prompt: run `SW records [--from DIR] [--to DIR]` (files the logs into `records/<deck>/` as JSON + Markdown and rebuilds `records/INDEX.md`; if the file is missing, write the record by hand from the pasted results), then update the project's handoff and log with what was missed and which ideas look shaky, and tell the parent in a few lines what to review. Agents read INDEX.md before writing the next test. Keep records out of public repos (gitignored here). Decks written from a child's schoolwork belong in the family's own project folder, not in this plugin: `decks/` here holds only the two samples.

## YouTube videos

A lesson video's transcript gives the facts to quiz on. Use fetchwright's `yt.py read URL` (captions, chapters, `&t=` links; opt-in route) and `yt.py clip URL A-B "question"` (Gemini reads the screen for spans of 2 minutes or less). Cite the `&t=` link and check numbers against a written source: auto-captions drop decimals.

## Maintenance

Evergreen unit: state in [evergreen.json](evergreen.json), [findings](RESEARCH.md), [changes](CHANGELOG.md), [lessons](LEARNINGS.md), [test runs](TESTS.md).
