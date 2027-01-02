# Learning design for study games

Rules the engine and decks follow, with the evidence base they come from. Check and extend in each refresh (RESEARCH.md).

| Rule | Where it shows | Basis |
|---|---|---|
| Ask, do not show: every item is a retrieval attempt | whole game | Testing effect / retrieval practice (Roediger & Karpicke 2006; Dunlosky et al. 2013 rate practice testing "high utility") |
| Feedback right after each answer, with the reason | `explain` panel | Feedback with explanation beats right/wrong only (Butler, Godbole & Marsh 2013) |
| A miss comes back 3 items later, until right | requeue in `answer()` | Spacing and successive relearning (Rawson & Dunlosky) |
| Typed recall as well as multiple choice | `type` questions | Generation effect; recall is harder and more durable than recognition |
| Distractors are real misconceptions | deck writing | MC with competitive lures can still drive retrieval (Little & Bjork) |
| Mix topics (shuffled order) | `shuffle` of the queue | Interleaving; a named study, mixed art styles over blocked practice, for classifying new unseen paintings (Kornell and Bjork, via Ahrens, How to Take Smart Notes, ch. 11.3-11.4) |
| At least one compare item in a mixed deck | `sw.py check` COMPARE-ITEM warning; `"compare": true` or "which rule fits / how is X different" wording | Shuffling alone mixes topics; choosing which idea fits is the skill interleaving trains (Oakley, A Mind for Numbers, ch. 4). Same-topic runs need no lint: the queue is shuffled every run |
| No lives, no game over; streak is the only thing lost | HUD | Low-stakes testing keeps anxiety down; failure must stay cheap |
| Rewards attach to correct answers and progress, are visible and immediate | XP, levels, gold streak blocks, tower, sounds | Game feedback loops (juice) for motivation; keep extrinsic rewards light so they do not crowd out the learning |
| End with a review list of first-try misses, with answers | finish screen | Points study time at what is not known yet |

## Hero and RPG layer (0.3.0)

- One persistent character across games gives a sense of long-term progress (competence) and lets the student choose (autonomy): class, name, which feat or stat at each level-up. Mark asked for D&D style feats and Kingdom Come Deliverance 2 style learn-by-doing skills.
- Study areas rise two ways: by use (every 15 right answers, like KCD2) and by training picks at level-up (like a D&D ability bump).
- Guard rails: feats change XP or give one strike-out hint per quest; none skips a question or hides the explanation, so the learning loop (retrieve, feedback, spaced retry until mastered) stays intact. Grit rewards getting a missed question right later, which praises fixing mistakes.

## Built in 0.5.0

- Day-2 warm-up: each finish stores that run's first-try misses per deck; the next run serves them first and the title screen says so.
- Day-2 warm-up list size: Cowan's narrower working-memory estimate, about four items rather than Miller's 7+-2, fits a short list shown mid-game better. `sw.py records` warns WARMUP-OVER-4 when a filed record's day-2 warm-up list runs past about 4 items, so a big miss list gets split into a follow-up deck instead of swamping the next title screen (Ahrens, How to Take Smart Notes, ch. 9.5; Cowan 2001).
- Boss round: after the main run, first-try misses come back once more, each on a timer (20 s choice, 30 s typed). Retrieval under light pressure; +15 XP per hit, no requeue, score unchanged, result in the record as `boss`. Skippable.
- Read-aloud: a "Read it to me" button speaks the question and the choices in on-screen order (speechSynthesis).

## World mode (0.8.0; the game moved out to studyquest on 2026-11-12, the lessons stay here)

- Mark asked for an open world instead of a roguelike path: free movement, a land that is mapped and built up from game to game, the same hero everywhere. Autonomy (where to go next) and visible long-term progress (the map, buildings that grow on replays) are the motivation; the learning loop is unchanged.
- Teach before testing: each region's signpost holds the sheet's notes, and a question can open them without penalty. A miss shows the reason, then the creature refuses to be asked again until another question has been answered (spacing), and returns in a new wording (variants), so the retry is retrieval, not echo.
- Keys come only from mastering a whole region, and the hall holds mixed apply questions, so the ending is gated by learning, never by exploring.
- No game over: zero hearts sends the hero back to camp with full hearts and nothing lost.
- Every play ends with a log and a notes prompt (see SKILL.md, Paper trail), so results reach the notes without the parent retyping them.
- Built in studyquest (2026-11-12/13): `steps`, smaller sub-questions after a first miss. Practice only (no heart lost, no score), shown once per question, and the reworded retry still comes later, so the steps scaffold without replacing retrieval.
- Level-up picks in the world (training or a feat). The pick card waits until no other card is open and takes clicks only, because a held movement key (WASD) would otherwise choose for the player.
- Cosmetics for gold: hats, capes and companions, seeded per merchant so shops differ. Nothing sold touches a question, so gold can never buy an answer.

## Match the question to the kind of content

| Content | What the student must do | Question or game form |
|---|---|---|
| Facts (names, dates, terms) | recall it on cue | typed recall, then mc with near-miss lures; speed rounds and the boss timer fit here |
| Concepts (a category: "mammal", "solid") | sort new cases in or out | mc of fresh examples and non-examples; "which one is NOT a..."; sorting by tapping |
| Rules and principles (cause and effect) | predict what happens | "what happens if..." scenarios, why-questions, steps after a miss |
| Procedures (a method with steps) | carry it out | lesson mode: worked example, faded steps, solo with generated numbers |

A deck usually mixes all four; pick the form per item, not per deck.

## Encoding aids (mnemonics) for bare facts and lists

Retrieval practice tests what is stored; these help store a hard bare fact in the first place. Use them for facts and ordered lists only, not for concepts, rules or procedures, and not on every deck: each costs a few minutes of teaching.

- Hook: tie a bare name, date or word to something meaningful. "Baker" the name is forgotten where "a baker" the job is kept, because the job links to known ideas (ch. 2). Optional per-question key `hook` (one line: the image or the link). Show it after a first miss, never before the first try, so retrieval stays first. `sw.py check` warns when a deck has 5+ typed-recall items and no hook. Showing it in game.html is not built yet.
- Vivid, acting image: funny, gross-silly or exaggerated, the item doing something (ch. 5). Never adult or violent, whatever the classical advice says. A hook the child makes up or picks from two or three beats one handed over.
- Abstract words need a concrete stand-in first; nonsense or abstract items are the hardest to encode (ch. 6).
- Ordered lists (planets, steps, a sequence of rulers): a route lesson, one item per spot on a place the child knows well (their home, the game map), recalled by walking it in order. The place supplies the order the items lack (ch. 5). Not built.
- Gist before verbatim: test the meaning first; ask for exact wording only where the wording is the point (a definition, an assigned poem). For a poem or speech, one image per line or point, and lean on the rhyme and rhythm it already has (ch. 6).
- Words that must be exact, before the typed recall: say them to somebody, on your feet, wanting something from them (who am I talking to, what should they do or feel?). Students told to do that kept 64% of a text word for word, students told to memorise it 45% (Kaufman, ed., The Complexity of Greatness, 2013, ch. 15; one research team, college students, no children).
- Chunking needs the pattern already known: teach the rule before a long sequence that uses it (ch. 3).
- Source: Joshua Foer, Moonwalking with Einstein (2011), ch. 2, 3, 5, 6. A journalist's account; the method is well supported for lists and ordered items, less for understanding. Book rules, unverified by a play test, except the hook warning.
- Elaborate: connecting the right answer to something already known is reported as a stronger learning method than rote repetition (Ahrens, How to Take Smart Notes, ch. 11.3; McDaniel and Donnelly 1996). Optional per-question key `elaborate` (one line: why or how this connects to something the student already knows), shown after a correct answer on a concept or rule item, distinct from `hook` (shown after a miss, for bare facts). `sw.py check` fails a non-string or empty value. Showing it in game.html is not built yet.

## Illusions of knowing, try-first and cumulative review (Make It Stick)

- Sure or guessing: an optional toggle before feedback on key-idea items (not on every item: a click each tires a child). Records list sure-and-wrong items first; those are the illusions of knowing that rereading never reveals (ch. 1, 5). Not built.
- End-of-round re-ask: keep the instant reason, and at round end ask each missed item once more before showing its answer. Do not drop instant feedback; long delays let a wrong answer set in (ch. 2). Not built.
- Try first in lessons: one unscored attempt at a problem not yet taught, before the worked example; never score it (ch. 4). After the example, state the rule in one line and group the review's misses by rule (ch. 6). Not built.
- Two surface forms per key idea: `variants` must change numbers, setting or wording frame, not only reword the stem. Math and science decks also get "which method fits?" items, the skill a blocked set never asks for (ch. 1, 3).
- Cumulative follow-ups: a follow-up deck re-asks a sample from every earlier deck in the unit, not only the last one's misses; predictable, frequent, low-stakes quizzes (ch. 8, sec. 31).
- Leitner level per item: records keep a level per item across plays; a miss drops it to level 1 and it returns next session, mastered items rarely (ch. 3). Not built.
- Praise effort, strategy and recovery ("you fixed it on the second try"), never traits ("smart", "genius"). `sw.py check` warns on trait words in `win`, `explain`, `scene`, `intro` and `practice` (ch. 7). Growth-mindset effects replicate smaller than first claimed: keep the wording, build nothing more on it.
- Tell the child why it feels hard: one line on the intro or finish that mixed, spaced practice feels slower but sticks (ch. 3).
- No false premise: a question's wording, or a wrong choice's setup, must not assert something false or plant a vivid wrong detail; it can be recalled later as fact (ch. 5).
- Too easy teaches nothing: a lesson at 100% first-try accuracy over several plays is errorless pacing; make the steps bigger (ch. 4).
- Source: Brown, Roediger, McDaniel, Make It Stick (2014). Book rules, unverified by a play test, except the praise warning.

## Speed and plateaus

- A speed round's target is the child's own best time cut by 10 to 20 percent, not one fixed timer; the boss timer's fixed 20/30 s is a starting value. The figure is one coach's instruction, not a measured optimum: measure (Foer ch. 8).
- A mastered deck replayed at the same difficulty is a plateau. Offer a "hard ones" round built from recent misses instead of a replay of the whole deck.
- Source: Foer ch. 8 (the OK plateau, after Ericsson). Not built; unverified.

## Writing multiple-choice items

`sw.py check` warns (never fails) on the cheap ones: a choice much longer than the others, and "all/none of the above".

- [ ] Choices are about the same length and grammar; the right one is not the longest or the most careful.
- [ ] One answer is clearly best. A "good vs better" item is fine only when the prompt says so ("which is the BEST reason") and `explain` says why the others fall short.
- [ ] Every wrong choice is a mistake a student really makes (see Distractors above), not filler. Write it before the right one: what the student does or believes, why that looks right, what it leads to. The first and last go into `because` ("You added the tops and the bottoms, so two halves came out as 2/4"). No such mistake to name: swap the choice. Fewer than two: ask it as typed recall (Moore, Map It, 2017, ch. 9 and 10; book rule).
- [ ] The prompt holds one true detail that makes the commonest mistake tempting (Map It, ch. 10; book rule).
- [ ] Look for the mistakes in published ones before making them up. Texas prints, for most released state tests of 2025, what a pupil probably did to reach every wrong choice ("rationales", on the [released tests page](https://tea.texas.gov/data-reports/staar/released-test-questions)); the older [item analysis reports](https://tea.texas.gov/data-reports/student-assessment-results/statewide-item-analysis-reports) give the share of pupils per choice. Write the mistake in your own words with your own numbers.
- [ ] The best lure does most of the work: in 2,025 items of those reports (2018 and 2019) the commonest wrong choice took half of all wrong picks and the top two took 80%. So two lures with a real mistake behind them beat four fillers. It does not sit at A more often than elsewhere, rather less (0.85 of chance; 0.82 in 2021 and 2022), so "never trust A" is no test tip.
- [ ] A concept item includes non-examples that look like examples (a whale for "fish"), so it tests the idea and not surface features.
- [ ] No "all/none of the above", no double negatives, no clue words shared only by the prompt and the answer.

## A worked answer with a mistake

`"type": "mend"`: the student taps the first wrong line, then mends it. In two trials with 208 and 390 middle school pupils, finding, explaining and mending errors in decimal problems did no better on the day and better a week later than solving the same problems (d = .33 in the larger one), and pupils liked it less ([McLaren, Adams and Mayer 2015](https://doi.org/10.1007/s40593-015-0064-x)).
- Take the mistake this student made. With 184 sixth graders, a right solution beside a wrong one beat the right one alone only when the wrong one was the pupil's own kind of mistake ([2026](https://doi.org/10.1016/j.learninstruc.2026.102395)).
- One mistake per answer, and every later line follows from it, as it would on paper. Teach the right way first; this is for practice, not for the first meeting.
- On paper or aloud, with a parent: two wrong answers to one problem, a slip and a wrong idea; which is nearer to right, and why? Each side first says the kindest thing about its own mistake. No key, so not for the game (Seale, Thinking Like a Lawyer, ch. 8; book rule).
- For a word problem, write the answer sentence with a gap before computing ("He needs ___ cases"): it holds the unit and what was asked (Seale, ch. 13; book rule).

## Before and after a session

- Pre-brief: the title screen says in one line what this run practices ("telling melting from dissolving").
- Debrief as an exam wrapper (Ambrose et al., How Learning Works, ch. 7): three questions after the review list: slips or not known yet, how did you get ready, what will you do differently. The notes prompt asks the agent to store the answers as `wrapper` in the record and show them at the start of the next game.
- Misconceptions: one explanation rarely shifts an embedded one (Ambrose ch. 1). Tag lures with `mis` and re-use each tag in 3+ later items in new settings; predict-then-reveal items ("what will happen if...?") let the child test the old belief first.
- Paired items (Ambrose ch. 4): same surface with different rules, different surface with one rule, marked with a shared `pair` id, so the child learns deep features, not looks.
- No credit without the reason (Zinsser, Writing to Learn, ch. 11): a key-idea mc item can carry `why`; a right pick with a wrong reason is a lucky guess, comes back, and is listed in the record.
- Beside the score show a word for the skill level (Starting, Getting there, Solid, Mastered) so the number means something to a child.

## Measuring learning honestly

The in-game score rises with requeues and is not proof of learning. The honest signal is the delayed retest: the same item (or its variant) asked days later, first try only. The day-2 warm-up and follow-up decks give that; when reading records, compare first-try results for the same items across days, not scores across runs.

## Named failures to avoid

- Pointsification: points and badges bolted onto a dull quiz, with nothing interesting to do. Rewards must sit on top of real practice and a reason to care (the story, the hero).
- Badge inflation: a badge for everything means nothing; keep them few and tied to mastery.
- Rewards crowding out interest: for a topic the child already likes, heavy rewards can make it feel like work. Keep strong extrinsic rewards for dull drill (spelling, facts); let interesting material carry itself.
- For kids: no variable-ratio rewards (loot-box style random payouts), no scarcity timers or streaks that punish a missed day.
- Playtest: run one session with rewards turned off. If the child still plays and learns, the core is sound; if not, the rewards were carrying a weak game.

## XP, gold and progress bars

- XP only goes up and is never spent; gold is the currency you spend. Never pay gold from XP or buy XP with gold. `scripts/verify_xp.py` checks the templates (run it after touching an award).
- A progress bar never stops at a full 100%: when one fills, show the next tier (next level, next mastery tier, the follow-up deck) so there is always a next step.
- Idea not built: a "this week" XP count beside the lifetime total, so a slow week still shows effort without resetting anything.
- No public status or leaderboards: these are single-child offline games.
- Easy picks must not pay better: wherever the child chooses (which deck, mode, hint or no hint), XP per minute on the easier pick must not beat the harder one, because learners paid for right answers keep choosing easy problems after the pay stops (Kapp, ch. 4). `verify_xp.py` warns on it; with no arguments it checks game.html, where replaying a mastered deck pays about 150 XP/min against 47 for a new deck (time and accuracy guessed) until the taper below is built; `--rates TABLE.json` checks another engine's choices.
- Source: Zichermann and Cunningham, Gamification by Design (2011), ch. 3. Book rules, unverified by a play test; the XP rule has the script check behind it.

## Consent, endings and fair rewards (0.14.0)

- Play is offered, never assigned as a chore: the child can pause or skip a day with no penalty and no lost progress. Forced play tends to lower both mood and results.
- Campaign, not endless: each topic arc has a finish state the child can reach and leave (a delayed retest passed). After that, the deck is review on request, not a treadmill.
- Never devalue what was earned: do not raise level thresholds, reprice gear or hand out a badge to everyone after the fact. Change rules for new progress only.
- Every currency has somewhere to go: if gold piles up with nothing worth buying, add a sink or stop paying it.
- Same-task rule: rewards come only from doing the study itself (answering, retesting), never from a side chore added next to it.
- Competition check: if any versus or race feature is added (sibling co-play, a beat-your-time mode), ask what the weakest player gets from it; if the answer is nothing, make it cooperative or race against their own past score.
- Loophole pass before shipping a reward: write down the cheapest way to earn it without learning (guess-spamming, replaying an easy deck, quitting before a miss) and close it.
- Source: Brian Burke, Gamify (2014), ch. 7-8. Book rules, unverified by a play test or script check.

## Observe, assess, respond (0.15.0)

Any adaptive feature is written as three lines before it is built: what the game observes, what that is taken to mean, what changes. Each part can stay simple; rules are enough, no model needed.

| Observe | Assess | Respond |
|---|---|---|
| the choice picked, first try or not | the misconception tagged on that wrong choice (noted when the deck is written, below) | its explanation, then a retry or `steps` aimed at that mistake |
| a long pause before answering | low confidence, not a wrong idea | offer the notes or a hint, no penalty |
| first-try results for the same items across days | where the child sits against a target success band | change difficulty for the next session only |

- Tag each wrong choice with the misconception it catches. A deck can say it in the item's `explain`; when an item has several plausible lures, write one short line per lure in `because`: on a miss the card shows the line of the picked choice, then `explain`. `sw.py check` warns when a list skips a wrong choice. Keep the verdict and the reason on the card; the book would let adults infer the error, and allows both for beginners (Moore, Map It, ch. 11).
- Difficulty moves between sessions, never mid-quiz. Live adaptation can raise stress for learners who cope poorly; a child should meet a stable run and a changed one tomorrow. Aim for a band where most first tries succeed but not all; the band numbers are ours to set by play test, the book gives none. Start near four in five first tries right (Hattie, The Sequel, ch. 11, after Wilson et al. 2019: a result about learning models, not a trial with children).
- Coverage: list the sheet's learning goals in the optional deck key `objectives` and tag questions with `objective`; `sw.py check` fails when a goal has no question or a question names an unknown goal.
- Questions an AI wrote get a check pass before the child plays: a second read (by the agent against the sheet, or by the parent) that each answer is right, each lure is wrong for a stated reason, and nothing contradicts the sheet. When a fact on the sheet changes, search the deck for every item that uses it.
- Source: Mangos and Ferraro (eds.), AI and Gamification Technologies for Complex Work Simulation and Training, ch. 3, 6, 7. The book is about adult, mostly military and workplace training; use with children is ours and unverified. Book rules, unverified, except the coverage rule, which `sw.py check` enforces.

## Session budget: about 30 questions a day (studyquest play test, 2026-12-02)

- A world deck of 30-90 questions is several hours; a child who plays it in one sitting tires and stops learning, and the parent saw that in a play test. Plan for about 25-35 questions an hour and stop there.
- Count per calendar day across every deck, not per deck: the hour belongs to the child, so switching decks must not reset it. Misses count; break-it-into-steps practice does not.
- At the budget, a calm card says it is a good place to stop, that everything is saved and why rest helps; the game saves and goes to the title. Hold back only the first question of an encounter, never cut a battle in half.
- Only a grown-up can extend it (a PIN set on first use: questions a day, No limit, +15 today). A deck may set its own default.
- Built and tested in studyquest (`session` deck key, tools/session_test.py); not yet confirmed by a second play test.
- Quest engine (2026-12-03): opt-in deck key `session` (5 to 200) shows the same calm card before a new question once today's count across every studywright game reaches it; the child picks stop and save or keep going (no grown-up PIN in the quest engine). `sw.py check` validates the range; `scripts/verify_session.js` measures the stop point.

## No refights: a missed question moves on (studyquest play test, 2026-12-02)

- A child who misses a creature's question and must fight the same creature again from full health feels stuck ("I can never beat it"). Two fixes: damage already dealt carries over, and the missed question moves to a different creature, so a retry looks and feels new while the item itself returns (in new words, as before).
- Never let the same foe kind sit next to itself: cycle a region's creatures through the biome's whole list before repeating; repeats elsewhere in a deck get a name prefix.
- Built and tested in studyquest (tools/norefight_test.py); not yet confirmed by a second play test.

## Ideas not built yet

- Match questions that teach by deduction (studyquest PR 118, 2026-11): pair new words with meanings, gated until the words they build on are mastered, all-or-nothing with count-only feedback ("3 of 5 right"), shuffled again on retry, and a gloss of terms already confirmed. The child works out a meaning from words met earlier instead of recalling it. Needs a mastery gate the quest engine lacks (it is built in studyquest's world engine); a quest-engine `match` kind would need the gate per topic first.

- World mode (now in studyquest): selling back, region labels for other decks on the map.

- Gear or titles for mastering a whole deck (e.g. "Naturalist" title after a 90%+ follow-up).

- Co-play: a parent or sibling plays alongside (takes turns, or answers a different deck on the same screen); talk about the answers is where much of the learning happens.

- Around-the-game lesson note: a short printed or on-screen note for the parent with what the game covers and two questions to ask at dinner, so the game sits inside a lesson rather than replacing it.

## Retention, tapering rewards and child-written questions (0.16.0)

- Show mastery per topic as a retention bar, not a completion bar: it slowly drains while a topic goes unreviewed and refills on a correct first try, so the bar says what the child still knows today.
- Taper rewards as a topic is mastered: full reward the first time a concept is got right, smaller ones for repeats of items already mastered, so the rewards point at new learning. Rewards stay fixed and predictable; the variable-ratio ban above still holds.
- Optional: let the child write a question of their own for a topic. An adult checks it before it enters a deck; unchecked questions never reach play.
- Source: Ferro, Gamification with Unity 5.x (ch. 1, 10). Book rules, unverified by a play test; none is built yet.

## Sort into bins, a collection book and own-best times (studyquest, 2026-11-17)

- Classification ideas (tissue / organ / organ system; natural / artificial selection; myth / fact) test better as one sort question than as several two-choice items: every card must be placed, so guessing one answer does not pass, and partial credit (cards in the right bin) shows how close the student was. Built as `type: "sort"` in studyquest world mode.
- A collection book (one page per idea mastered, kept across replays) gives a visible, fixed-rule goal that also works as a review sheet: each page repeats the answer and the reason.
- Timing a region against the student's own best adds pace without comparison to others; keep it off scored questions and never punish a slower time.

## Homework finale and showing the working (studyquest, 2026-11-18)

- Homework finale: the real worksheet problems go in the deck marked `homework: true`. They stay off the map and are asked only by the final boss once every region is mastered, so the game teaches the method on its own practice items first (a teaching ladder built from the worksheet), then the homework is the climax. Answers are stored as a hash and graded by it; a miss reveals nothing and costs nothing, so the game never hands out the homework answers and the child still does the work. Typed numeric answers must match exactly (no fuzzy matching on numbers).
- Homework night, short form (2026-11-19): when the sheet is due tonight, about 10 warm-up items are enough: one for the rule in words, then one per step the sheet uses (find the angle, find the missing part, write the equation, x on both sides, plug x back in), each on new numbers that are not any of the sheet's answers. Then the sheet's own problems as the finale. Solve the whole sheet before writing the deck and check it against any built-in answer key (a riddle code, a matching table); a mismatch means a misread figure. Figures cannot go into finale items, so state each figure in words (which side is extended past which point, which angles are given) and say which sheet problem it is, so the child can look at the paper.
- Show how a number was reached: every number the game shows (damage, score, reward) appears as its sum of parts (move + gear, base + bonus). The child sees why the number is what it is, which is a small arithmetic lesson in itself and makes the rules learnable instead of magic.

## Reward names, two voices, feedback timing (Kapp, second pass, 2026-11-20)

- Feat, badge and title names are read like praise: no trait words, and never a mocking name for a miss; a near-miss award says "almost" kindly. `sw.py names` lints the engine files and `sw.py check` lints a deck's optional `feats`, `badges` and `titles`.
- Two voices: one character explains (the reason, the method) and a different one cheers (praise, streaks); do not fold both into one mentor line. Small studies, test with the child first.
- Fade feedback timing by mastery: first sight of an item always gets the instant reason; on review rounds of items already mastered the reason may wait until the round ends, so the child judges first. Small studies (adult lab), test with the child first.
- Source: Kapp, The Gamification of Learning and Instruction (2012), ch. 4 (rewards, avatars) and ch. 10 (notification, goal orientation). Book rules, unverified, except the name lint and the XP-per-minute warning.

## Help ladders, idle hints and input gates (measured on a live kids' game, 2026-11-20)

- Help ladder keyed to miss count for typed answers: each extra miss unlocks one more help (the sentence, then the spoken word, then the next letter), and the screen shows how many tries until the next help. Two presets: easier at 0/2/4 misses, harder at 3/5/7.
- Never ask a missed item again straight away. A game that drew the retry at random with 50% odds asked it immediately 47% of the time, so the child echoed an answer shown 2 s earlier. Keep the fixed "comes back 3 items later" spacing.
- Hold the miss feedback about 2.2 s with input locked, and after praise gate the advance for about 1.2 s, so a mashed key cannot skip either the reason or the praise.
- Co-play for mixed ages on one screen (adds to the co-play idea above): give the reader and the pre-reader different jobs, with idle hints after about 9-13 s for the pre-reader and about 30 s for the reader.
- Source: one open-source kids' word game played headless and timed (harvest notes, 2026-11-20). Numbers from that game, not yet play-tested here.

## Next actions, purpose and reward gates (GTD for Teens, Newport, Pink; 2026-11-29)

- Word the `practice` line as a next action: the specific skill and the form of practice, not a subject label. A concrete next step gets started where a vague label stalls (Allen, Getting Things Done for Teens, next actions). `sw.py check` warns VAGUE-PRACTICE.
- Lesson intros name two things apart: what doing looks like (the next practice step) and what done looks like (the mastery bar that ends it), so the child knows where the stopping point is (same book, its project-clarifying questions).
- Building a deck and playing it are separate sittings by design: the adult or agent organizes the material, the child only recalls. Newport warns against organizing and reviewing in the same session (How to Become a Straight-A Student, ch. 2); a child-written question round is its own activity, not mixed into a recall run.
- Promise XP up front only for drill (recall, facts, spelling, computation). For open-ended items (explain in your own words, design, write) make no advance offer; any reward comes after, unannounced, as an acknowledgment (Pink, Drive, ch. 2 and 2A). This sharpens the crowding-out line above with a rule for when the offer is made.
- Every deck states why it matters in one line in the `intro` or `practice` (Pink, ch. 6 homework test). `sw.py check` warns NO-WHY-LINE.
- Homework test before handing a deck over (Pink, ch. 2A and the toolkit), a manual checklist:
  - [ ] Choice: the child picks something real (order of topics, hint or no hint, mode), not just the answer.
  - [ ] Stretch: some items sit just past what the child can already do; it is not a repeat of mastered items.
  - [ ] Purpose: the why line exists and is in words the child would use.
- Tier tracks the child, not the sheet: set or move `tier` 1-3 from the child's recent first-try results (records, delayed retests), so the run stays in the zone of clear goals, instant feedback and a challenge matched to skill (Pink, ch. 5, flow). A topic cleared on first try moves up a tier next time; one missed twice moves down.
- Sources: Allen, Getting Things Done for Teens (2018); Newport, How to Become a Straight-A Student (2006), ch. 2; Pink, Drive (2009), ch. 2, 2A, 5, 6. Book rules, unverified by a play test, except the two check warnings.

## Retest ladder, sleep, breaks, styles and feedback levels (Carey, Willingham, Oakley, Hattie; 2026-11-29)

- Delayed-retest ladder: after a deck is mastered, retest about 1-2 days later, then about a week, then about a month, relearning to mastery each time (Carey, How We Learn, ch. 4). This gives "days later" a schedule.
- First quiz early: run the first recall round soon after the sheet is read, not after a long reread (Carey, ch. 5).
- Sleep tip for the parent: study in the evening, retest the next morning; the last review before a test goes the evening before (Carey, ch. 10). One lab result, adults.
- Breaks: after about 15 items or minutes (about 5 for young children) offer a skippable break card and resume with no penalty (Oakley, Learning How to Learn, ch. 2-3; Oakley et al., Uncommon Sense Teaching, ch. 3-4). Built in game.html as `break_every` / `break_minutes` with a return alarm (0.30.0).
- Leave and return: a hard typed or boss item may be sent 3-4 places down without counting a miss; homework starts with a short look at the hardest item, then switches to easy ones (Oakley, ch. 15; Uncommon Sense Teaching, ch. 4). Built as the "Come back to this" button (0.29.0).
- No learning-style tailoring: never split decks into visual, auditory or kinesthetic versions; read-aloud and heroes are preferences, not style matching (Willingham, Why Don't Students Like School, ch. 7).
- Concept items: ask "what do these 2-3 different cases share?" and "make your own example" instead of reciting a definition (Willingham, ch. 4, which says it is not tested much; Uncommon Sense Teaching, ch. 6).
- Mixed review should not show the topic label on screen, so the child has to pick the method (Willingham, ch. 5). Manual rule for now.
- Feedback levels: `explain` gives the task reason; a strategy line (how to check, which rule) may follow; after repeat misses, prompt a self-check. On a miss caught by a tagged misconception, name the held idea and why it fails before the rule. Report progress against the goal and the child's own earlier runs, never other children. Keep praise out of the reason: `sw.py check` warns FEEDBACK-MIXED-PRAISE (Hattie, Visible Learning for Teachers, ch. 7). Hattie finds praise adds little to learning, so keep any `win` praise short and separate from the reason.
- A reason that only says the question and its answer again is no feedback: add why, what the near miss gets wrong, or a `hook`. `sw.py check` warns (EXPLAIN-BARE). It sees only a reason without one new word; a padded repeat passes, so read the short ones yourself (Hattie, The Sequel, ch. 14, citing Timmerman and Kruepke 2006).
- A deck made from a reading passage holds one or two items that no single sentence answers ("which line goes against an earlier one?", "what did the writer leave out between these two?"). Readers set a low bar for having understood: four in ten high school students asked about a short text never mentioned a flat contradiction in it (Willingham, The Reading Mind, 2017, ch. 5). Mark a planted false line as planted. Check each such item against every sentence alone; no deck of ours has tried it yet.
- The finish screen names one next step: the topic missed most, on paper, then explained aloud; after a perfect run a use outside the sheet. Feedback on what to do next is the kind learners act on (Hattie, The Sequel, ch. 11).
- Success criterion: each deck's `objectives` can be shown to the child as an "I can ..." line on the title screen (Hattie, ch. 4 and 7). Not yet built.
- Read the graded or filled-in worksheet before writing items, and sort each wrong answer by cause. A table filled one row off (neutrons and metal/nonmetal answers written on the next row) is a layout slip: one 'keep each answer on its own row' line in the teach text and items that each ask one cell are enough. A real gap (a coefficient read as '1 molecule') needs a rule and three or more items tagged with the same `mis`. Right answers on the sheet get one quick item each, not a whole region (studyquest element-isles deck, 2026-12-02; not yet checked by a play test).
- Sources: Carey, How We Learn (2014); Willingham, Why Don't Students Like School (2009); Oakley, Learning How to Learn (2018); Oakley, Rogowsky and Sejnowski, Uncommon Sense Teaching (2021); Hattie, Visible Learning for Teachers (2012) and Visible Learning: The Sequel (2023; its averages mix causes with links, so never quote one as a ranking). Book rules, unverified by a play test, except the check warnings.

## Kid copy, stuck, picture walk and teach-back (Oakley, Sejnowski and McConville, Learning How to Learn, kids and teens edition, 2018; 2026-12-05)

- Copy rule for every card a child reads: kid words, short sentences, and one concrete picture per method (kids holding hands for a solid, a pinball for wandering thinking), never a stack of metaphors and no brain-science words (neurons, working memory, diffuse mode). The metaphor is a handle, not a claim: never tell a child their memory is small or fixed (note to parents; ch. 7).
- Two kinds of stuck need different fixes: never understood the example (go back to it, ask, find another explanation) versus understood but cannot use it (take a break). Ask which before offering a break; the stuck card does this (ch. 2).
- A break is timed like the work, with an alarm at the end, because coming back is the hard part. Good breaks move the body or use music without words; screens only briefly (ch. 2, 3).
- Picture walk before new material: one to two minutes on titles, pictures and bold words, and try one end question first, so the lesson has hooks to hang on. Lesson `preview` (ch. 1, 3).
- Teach-back at the end: explaining out loud to a grown-up or an object finds the gap; the child's own likely test question is good prep and good material for the next deck (ch. 8, 15, 16).
- Cautions: study-in-different-places and handwriting-beats-typing rest on small or weakened findings; do not build rules on them (ch. 13, 14).
