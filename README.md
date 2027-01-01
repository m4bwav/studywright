# studywright

![A worksheet on a study desk with glowing quiz cards, gems and a small block tower rising from it](https://raw.githubusercontent.com/m4bwav/studywright/main/.github/images/banner.jpg)

Photos of a worksheet in, a study game out. Each game is one HTML file that runs offline in any browser:

- asks about every blank and every row of the sheet, multiple choice and typed answers (typos forgiven);
- says right or wrong after each answer and **why**, and on a miss first why the choice that was picked is wrong;
- puts a missed question back a few turns later, in other words when the deck has them, until it is answered right (mastery, not one pass);
- lets a child put a question off, explains it another way after a second miss, and takes breaks with a bell;
- XP, levels, streak bonus (gold blocks, double XP at 3+), a 3D tower that grows with every right answer, sounds, and a "review these before the test" list with answers at the end;
- saves the results as a file, so that the next deck asks again what was missed.

![A wrong answer in the sample game: Liquid was picked, Solid is right, and the card gives both reasons](https://raw.githubusercontent.com/wiki/m4bwav/studywright/images/quest-miss.png)

New to this? Start with [Getting started](https://github.com/m4bwav/studywright/wiki/Getting-started). The script needs [Python 3.9+](https://github.com/m4bwav/studywright/wiki/Install-Python) and nothing else.

```
python skills/studywright/scripts/sw.py build skills/studywright/decks/sample-states-of-matter.json games/sample-states-of-matter.html
```

| Command | What it does |
|---|---|
| `sw.py check DECK.json` | finds mistakes in a deck: a wrong answer number, a reason that only repeats the answer, choices whose length gives the answer away |
| `sw.py build DECK.json OUT.html` | checks the deck and writes the game |
| `sw.py records` | files the results from the Downloads folder and lists what was missed |
| `sw.py names` | reads feat and badge names for praise of the person instead of the work |
| `sw.py toworld DECK.json OUT.json` | a draft for the separate open-world game |

Deck format and the learning design rules are in [skills/studywright/SKILL.md](skills/studywright/SKILL.md). Hard words can carry a deck glossary: they show a hover or tap card in plain words, or the original wording if the reader prefers. A second builder, lesson mode, teaches a method step by step before it tests it.

The plugin is also a knowledge base on building learning games: the research is in [RESEARCH.md](skills/studywright/RESEARCH.md) and the design rules, with what each build taught, are in [learning-design.md](skills/studywright/references/learning-design.md). The open-world study RPG that started here is now a separate game.

## Privacy

Nothing is collected or sent. The script works on your disk alone. A game keeps the hero in the browser's local storage and saves the results to the Downloads folder; online it loads three.js from cdnjs.cloudflare.com. Your agent sees the photos you give it, under that app's own privacy policy.

## Works with

- **[ludowright](https://github.com/m4bwav/ludowright)**: designing a commercial game belongs to ludowright; studywright builds learning games and decks.
- **[everscout](https://github.com/m4bwav/everscout)**: the `learning-games` beat feeds new research and tools into studywright's refreshes.
- **[askwright](https://github.com/m4bwav/askwright)**: choices about a learner's deck or schedule that need a person (what to drop, how hard to push) can go on an askwright page.

The wiki's [Works with](https://github.com/m4bwav/studywright/wiki/Works-with) page describes each pairing in more detail.

## Install

Claude Code:

```
/plugin marketplace add m4bwav/studywright
/plugin install studywright@studywright
```

Google Antigravity: `agy plugin install https://github.com/m4bwav/studywright`.
