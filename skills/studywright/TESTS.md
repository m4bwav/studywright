# Tests

Related: [SKILL.md](SKILL.md), [RESEARCH.md](RESEARCH.md), [CHANGELOG.md](CHANGELOG.md), [LEARNINGS.md](LEARNINGS.md).

Skill evals: [evals/evals.json](evals/evals.json), six cases (two triggers, two decoys, two actions), written on 2026-12-22 and not run yet.

Manual: build both decks, play through in browser answering every 5th wrong; the miss must return and appear on the end review list with its answer. Passed 2026-11-10.

Script: `python scripts/test_verify_xp.py` and `python scripts/verify_xp.py` (XP never drops, never spent, separate from gold). Passed 2026-11-13.

Script: `python scripts/test_sw_objectives.py` (objective coverage in `sw.py check`). Passed 2026-11-14.

Script: `python scripts/test_sw_hooks.py` (hook key and bare-fact warning in `sw.py check`). Passed 2026-11-19.

Script: `python scripts/test_sw_names.py` (reward-name lint in `sw.py check` and `sw.py names`) and the new rate tests in `test_verify_xp.py` (easy picks must not pay more XP per minute). Passed 2026-11-20.

Script: `python scripts/test_sw_reuse.py` (misconception reuse, pairs, why follow-up, predict items in `sw.py check`). Passed 2026-11-21.

Script: `python scripts/test_sw_glossary.py` (glossary match logic, its JS twin under node, glossary check rules, cross-deck missing-term warning). Headless Chrome probe of the built states-of-matter sample (cards, viewport clamp, register switch). Passed 2026-11-21.

Script: `python scripts/test_sw_purpose.py` (VAGUE-PRACTICE and NO-WHY-LINE in `sw.py check`). Passed 2026-11-29.

Script: `python scripts/test_sw_books3.py` (the `elaborate` key check and the WARMUP-OVER-4 day-2 warm-up size warning in `sw.py records`). Passed 2026-11-29.

Script: `python scripts/test_sw_bare.py` (EXPLAIN-BARE in `sw.py check`, and the next-step line of the finish screen under node). Headless Chrome look at the finish screen of the built states-of-matter sample. Passed 2027-01-01.
