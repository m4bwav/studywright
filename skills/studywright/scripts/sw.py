#!/usr/bin/env python3
"""studywright CLI (standard library only).

  sw.py check DECK.json            validate a deck (prints standards coverage when coded)
  sw.py build DECK.json OUT.html   validate, then write a standalone game page
  sw.py names [FILE ...]           lint feat, badge and title names in engine files
                                   (default: templates/*.html and kit.js)
  sw.py toworld DECK.json OUT.json [--hall-topic T] [--hall-name N] [--boss guardian|king|queen]
        turn a checked quest deck into a studyquest world deck draft: one region per
        topic, then a walled hall (a tower) holding the last topic (or --hall-topic)
  sw.py records [--from DIR] [--to DIR]
        file the studywright-*.json records the games save (default from
        ~/Downloads) into DIR/<deck>/ as JSON + Markdown and rebuild DIR/INDEX.md,
        the paper trail agents read before writing the next test (default ./records);
        warns WARMUP-OVER-4 when a filed record's day-2 warm-up list tops about 4 items
"""
# harvestwright: sq-teks https://github.com/m4bwav/studyquest/pull/145 tier - 2026-12-03 (check_standards)
# harvestwright: sq-session-budget https://github.com/m4bwav/studyquest/pull/147 tier - 2026-12-03 (check_session)
import json, re, sys, html
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "templates" / "game.html"
LESSON = HERE.parent / "templates" / "lesson.html"
LESSON_KINDS = {"mean", "spread", "madTeach", "mad", "read", "both"}  # encounter kinds lesson.html knows


WARNS = []  # item-writing hints: printed, never fail a build


def lint_mc(q, tag):
    ch = [str(c) for c in q.get("choices", [])]
    if len(ch) < 3:
        return
    lens = sorted(len(c) for c in ch)
    if lens[-1] > 2 * max(lens[-2], 8):
        WARNS.append(f"{tag}: one choice is much longer than the rest (a length clue); even them out")
    low = [c.lower() for c in ch]
    if any(x in ("all of the above", "none of the above") for x in low):
        WARNS.append(f"{tag}: avoid 'all/none of the above'; write one clearly best answer")


def check_item(q, tag):
    errs = []
    t = q.get("type", "mc")
    if t == "mc":
        ch = q.get("choices", [])
        if len(ch) < 2:
            errs.append(f"{tag}: mc needs 2+ choices")
        if not isinstance(q.get("answer"), int) or not 0 <= q["answer"] < len(ch):
            errs.append(f"{tag}: answer must index into choices")
        if len(set(ch)) != len(ch):
            errs.append(f"{tag}: duplicate choices")
        if not q.get("ordered"):
            lint_mc(q, tag)
    elif t == "type":
        if not q.get("accept"):
            errs.append(f"{tag}: type needs 'accept' list")
    else:
        errs.append(f"{tag}: unknown type {t}")
    return errs + check_kinds(q, tag) + check_because(q, tag)


# harvestwright: map-it-the-hands-on-guide Moore, Map It (2017), ch. 9 and 11 tier A 2027-01-01
ABOUT_STUDENT = re.compile(r"^\W*((the |a |some |many )?(students?|learners?|child|kids)\b|(confus|think|assum|believ|mistak|forg[eo]t)\w*s\b|(common )?(misconception|mistake)\b)", re.I)


def check_because(q, tag):
    """Optional `because`: a list parallel to `choices` with the mistake behind each wrong choice, shown
    when that one is picked. A malformed list fails; a wrong choice left out of it is a warning."""
    if "because" not in q:
        return []
    bs, ch = q["because"], q.get("choices", [])
    if q.get("type", "mc") != "mc" or not isinstance(bs, list) or len(bs) != len(ch) or not all(b is None or isinstance(b, str) for b in bs):
        return [f"{tag}: 'because' must be a list of texts as long as 'choices', null for the right one (mc only)"]
    if isinstance(q.get("answer"), int) and 0 <= q["answer"] < len(bs) and (bs[q["answer"]] or "").strip():
        return [f"{tag}: because[{q['answer']}] is the right answer; leave it null and say why in 'explain'"]
    gaps = [str(i) for i, b in enumerate(bs) if i != q.get("answer") and not (b or "").strip()]
    if gaps:
        WARNS.append(f"{tag}: because has no line for choice {', '.join(gaps)}: name the mistake, or swap the choice for one that has a mistake behind it")
    about = [str(i) for i, b in enumerate(bs) if b and ABOUT_STUDENT.search(b)]
    if about:
        WARNS.append(f"{tag}: because {', '.join(about)} talks about the student; the student reads it, so say what is wrong with the choice")
    return []


MISTAKE_KINDS = ("concept", "slip", "misread", "procedure")


def check_kinds(q, tag):
    """Optional `kinds`: a list parallel to `choices` naming the mistake each wrong choice shows.
    Absent is fine and silent; only a malformed list fails."""
    if "kinds" not in q:
        return []
    ks, ch = q["kinds"], q.get("choices", [])
    if q.get("type", "mc") != "mc" or not isinstance(ks, list) or len(ks) != len(ch):
        return [f"{tag}: 'kinds' must be a list as long as 'choices' (mc only)"]
    errs = []
    for i, k in enumerate(ks):
        if k is None or k == "":
            continue
        if i == q.get("answer"):
            errs.append(f"{tag}: kinds[{i}] is the right answer; leave it null")
        elif k not in MISTAKE_KINDS:
            errs.append(f"{tag}: kinds[{i}] '{k}' unknown (use {', '.join(MISTAKE_KINDS)})")
    return errs


# harvestwright: seale-colin-thinking-like-a-lawyer Seale, Thinking Like a Lawyer (2nd ed.), ch. 8 tier A 2027-01-01
def mend_item(q, tag):
    """`"type": "mend"`: a worked answer with one mistake. `lines` are its lines in order, `wrong` is the place
    (from 0) of the first wrong line, `fix` is that line as it should be (a list of accepted texts, or
    {choices, answer}). The student taps the wrong line, then mends it. Returns (mc item for the page, errors)."""
    ls, w, fix = q.get("lines"), q.get("wrong"), q.get("fix")
    if not isinstance(ls, list) or len(ls) < 2 or not all(isinstance(x, str) and x.strip() for x in ls):
        return q, [f"{tag}: mend needs 'lines', the worked answer line by line (2 or more texts)"]
    if not isinstance(w, int) or isinstance(w, bool) or not 0 <= w < len(ls):
        return q, [f"{tag}: mend needs 'wrong', the place of the first wrong line, counted from 0"]
    fix = [fix] if isinstance(fix, str) else fix
    pick = isinstance(fix, dict)
    if not pick and not (isinstance(fix, list) and fix and all(isinstance(x, str) and x.strip() for x in fix)):
        return q, [f"{tag}: mend needs 'fix', a list of texts that count as the right line, or {{choices, answer}}"]
    if pick and not (isinstance(fix.get("choices"), list) and all(isinstance(x, str) and x.strip() for x in fix["choices"])):
        return q, [f"{tag}: mend 'fix' needs 'choices', a list of texts, and 'answer', the place of the right one"]
    bare = lambda x: re.sub(r"\s+", "", x).lower()
    good = [fix["choices"][fix["answer"]]] if pick and isinstance(fix.get("answer"), int) and 0 <= fix["answer"] < len(fix.get("choices") or []) else [] if pick else fix
    if bare(ls[w]) in map(bare, good):
        return q, [f"{tag}: 'fix' is the wrong line again"]
    told = [i for i, x in enumerate(ls) if bare(x) in map(bare, good)]
    if told:
        return q, [f"{tag}: the right line already stands in 'lines' at place {told[0]}; after the mistake every line follows from it, up to a wrong result"]
    # a line like "a<b" is no tag: the page would read it as one and lose the rest
    plain = lambda x: re.sub(r"<(?!/?(?:b|i|u|em|strong|sub|sup|br|small)\s*/?>)(?=[A-Za-z/!])", "&lt;", x)
    ls = [plain(x) for x in ls]
    if pick:
        fix = {**fix, "choices": [plain(x) for x in fix["choices"]]}
    out = {k: v for k, v in q.items() if k not in ("lines", "wrong", "fix")}
    ask = f"The line that went wrong: <b>{ls[w]}</b>. " + ("What should it say?" if pick else "Write it the way it should be.")
    out.update(type="mc", mend=True, ordered=True, choices=ls, answer=w, why={"q": ask, **(fix if pick else {"accept": fix})},
               because=[None if i == w else "that line is still right. The mistake comes after it." if i < w
                        else "the trouble starts higher up. Look for the first line that went wrong." for i in range(len(ls))])
    return out, []


def check_lesson(deck):
    errs = []
    for k in ("id", "title", "subject", "intro", "skills", "map", "contexts", "gold"):
        if k not in deck:
            errs.append(f"lesson deck missing '{k}'")
    sk = deck.get("skills", {})
    for i, ly in enumerate(deck.get("map", []), 1):
        if ly.get("skill") not in sk:
            errs.append(f"map stage {i}: skill '{ly.get('skill')}' not in skills")
        if ly.get("kind") not in LESSON_KINDS:
            errs.append(f"map stage {i}: unknown kind '{ly.get('kind')}' (known: {', '.join(sorted(LESSON_KINDS))})")
    missing = set(sk) - {ly.get("skill") for ly in deck.get("map", [])}
    if missing:
        errs.append(f"skills never taught on the map: {', '.join(sorted(missing))}")
    for k in ("guided", "solo"):
        if not isinstance(deck.get("gold", {}).get(k), int):
            errs.append(f"gold.{k} must be a whole number")
    for i, c in enumerate(deck.get("contexts", []), 1):
        for k in ("intro", "what", "unit", "names", "lo", "hi", "boost", "group", "pickIntro"):
            if k not in c:
                errs.append(f"context {i}: missing '{k}'")
        if c.get("hi", 0) - c.get("lo", 0) < 20:
            errs.append(f"context {i}: hi - lo must be 20+ so spread pairs fit")
        if len(c.get("names", [])) < 2 or len(c.get("group", [])) < 4:
            errs.append(f"context {i}: needs 2 names and 4 group names")
    if "banned" in deck:
        errs.append("use banned_hashes, never raw worksheet data sets, in a committed deck")
    return errs


def check(deck):
    if deck.get("mode") == "lesson":
        return check_lesson(deck) + check_glossary(deck) + check_preview(deck)
    errs = []
    if deck.get("mode") == "world":
        errs.append("world decks moved to the studyquest game on 2026-11-12; this plugin builds quest and lesson decks")
    for k in ("id", "title", "subject", "intro", "questions"):
        if k not in deck:
            errs.append(f"deck missing '{k}'")
    qs = deck.get("questions", [])
    if len(qs) < 8:
        errs.append(f"only {len(qs)} questions; aim for 15+ so every sheet item is covered twice")
    seen = set()
    for i, q in enumerate(qs, 1):
        tag = f"q{i}"
        if q.get("q") in seen:
            errs.append(f"{tag}: duplicate prompt")
        seen.add(q.get("q"))
        if q.get("type") == "mend":
            q, bad = mend_item(q, tag)
            errs += bad
            if bad:
                continue
            qs[i - 1] = q
        if not q.get("explain"):
            errs.append(f"{tag}: needs 'explain' (the why, shown after every answer)")
        errs += check_item(q, tag)
        for k in ("variants", "steps"):
            v = q.get(k, [])
            if not isinstance(v, list):
                errs.append(f"{tag}: '{k}' must be a list of questions")
                continue
            for j, sub in enumerate(v, 1):
                if not sub.get("q"):
                    errs.append(f"{tag}.{k}{j}: needs 'q'")
                errs += check_item(sub, f"{tag}.{k}{j}")
    errs += check_objectives(deck)
    errs += check_standards(deck)
    errs += check_session(deck)
    errs += check_hooks(deck)
    errs += check_elaborate(deck)
    errs += check_reuse(deck)
    errs += check_glossary(deck)
    errs += check_stuck_break(deck)
    check_praise(deck)
    check_explain_praise(deck)
    check_explain_bare(deck)
    check_purpose(deck)
    check_compare(deck)
    return errs


def gloss_key(s):
    return " ".join(str(s).lower().split())


def gloss_index(glossary):
    """term and aliases -> entry; the first entry wins (same rule as templates/glossary.js)."""
    idx = {}
    for e in glossary or []:
        for t in [e.get("term")] + list(e.get("aliases") or []):
            if t and gloss_key(t) not in idx:
                idx[gloss_key(t)] = e
    return idx


def gloss_find(text, idx):
    """Python twin of GL.find in glossary.js: longest phrase up to 4 words; a final word ending
    in s falls back to the singular. Returns (start, end, term) tuples."""
    ws = list(re.finditer(r"[A-Za-z][A-Za-z'-]*", text))
    out, i = [], 0
    while i < len(ws):
        hit = None
        for n in range(min(4, len(ws) - i), 0, -1):
            a, b = ws[i], ws[i + n - 1]
            seg = text[a.start():b.end()]
            if n > 1 and not re.fullmatch(r"[A-Za-z'-]+(\s+[A-Za-z'-]+)*", seg):
                continue
            k = gloss_key(seg)
            e = idx.get(k)
            if e is None and re.search(r"[^s]s$", k):
                e = idx.get(k[:-1])
            if e is not None:
                hit = (a.start(), b.end(), e["term"], n)
                break
        if hit:
            out.append(hit[:3])
            i += hit[3]
        else:
            i += 1
    return out


def check_glossary(deck):
    """Optional `glossary`: [{term, def, plain, aliases?}]. Missing text fails; long plain text and duplicates warn."""
    g = deck.get("glossary")
    if g is None:
        return []
    if not isinstance(g, list):
        return ["'glossary' must be a list of {term, def, plain}"]
    errs, seen = [], set()
    for i, e in enumerate(g, 1):
        tag = f"glossary{i}"
        if not isinstance(e, dict) or not str(e.get("term", "")).strip():
            errs.append(f"{tag}: needs 'term'")
            continue
        tag += f" ({e['term']})"
        for k, why in (("def", "the original wording"), ("plain", "simpler words a child can read")):
            if not str(e.get(k, "")).strip():
                errs.append(f"{tag}: needs '{k}' ({why})")
        al = e.get("aliases")
        if al is not None and not isinstance(al, list):
            errs.append(f"{tag}: 'aliases' must be a list")
            al = None
        if str(e.get("def", "")).strip() and len(str(e.get("plain", ""))) > len(str(e["def"])):
            WARNS.append(f"{tag}: plain text is longer than def; plain should be the easier read")
        for t in [e["term"]] + (al or []):
            k = gloss_key(t)
            if k in seen:
                WARNS.append(f"{tag}: duplicate term '{t}'; the first entry wins")
            seen.add(k)
    return errs


XDECK_SKIP = {"glossary", "id", "accept", "banned_hashes", "answer"}


def deck_text(v, key=None):
    """All lesson and quiz strings in a deck, minus the glossary, ids and answers."""
    if key in XDECK_SKIP:
        return
    if isinstance(v, str):
        yield v
    elif isinstance(v, list):
        for x in v:
            yield from deck_text(x)
    elif isinstance(v, dict):
        for k, x in v.items():
            yield from deck_text(x, k)


def check_xdeck(deck, path):
    """WARN once per term that a sibling deck (same folder) glosses, this deck's text uses,
    and this deck's glossary lacks. Same matcher as the word cards."""
    path = Path(path)
    other = {}
    for f in sorted(path.parent.glob("*.json")):
        if f.resolve() == path.resolve():
            continue
        try:
            g = json.loads(f.read_text(encoding="utf-8")).get("glossary")
        except (ValueError, OSError, AttributeError):
            continue
        for e in g if isinstance(g, list) else []:
            if isinstance(e, dict) and e.get("term"):
                for t in [e["term"]] + list(e.get("aliases") or []):
                    other.setdefault(gloss_key(t), (e, f.name))
    if not other:
        return
    own = gloss_index(deck.get("glossary") if isinstance(deck.get("glossary"), list) else [])
    idx = {k: e for k, (e, _) in other.items()}
    where = {id(e): n for e, n in other.values()}
    done = set()
    for text in deck_text(deck):
        for _, _, term in gloss_find(text, idx):
            k = gloss_key(term)
            if k in done:
                continue
            done.add(k)
            e = other[k][0]
            if any(gloss_key(t) in own for t in [e["term"]] + list(e.get("aliases") or [])):
                continue
            WARNS.append(f"glossary: '{term}' is used here and defined in {where[id(e)]}, but missing from this deck's glossary")


def check_hooks(deck):
    """Optional per-question 'hook': a mnemonic (a vivid image or a link to something known)
    shown after a first miss, never before the first try. Fails on a non-string hook;
    warns when a deck has 5+ typed-recall items and none has a hook (bare-fact deck)."""
    errs, typed, hooked = [], 0, 0
    for i, q in enumerate(deck.get("questions", []), 1):
        h = q.get("hook")
        if h is not None:
            if not isinstance(h, str) or not h.strip():
                errs.append(f"q{i}: 'hook' must be a non-empty string")
            else:
                hooked += 1
        typed += q.get("type") == "type"
    if typed >= 5 and hooked == 0:
        WARNS.append(f"{typed} typed-recall items and no 'hook': give the hardest bare facts a mnemonic hint")
    return errs


def check_elaborate(deck):
    """Optional per-question 'elaborate': a one-line prompt connecting the right answer to
    something the student already knows, shown after a correct answer on a concept or rule
    item (distinct from 'hook', which is a mnemonic shown after a miss on a bare fact).
    Fails on a non-string or empty elaborate."""
    errs = []
    for i, q in enumerate(deck.get("questions", []), 1):
        e = q.get("elaborate")
        if e is not None and (not isinstance(e, str) or not e.strip()):
            errs.append(f"q{i}: 'elaborate' must be a non-empty string")
    return errs


def check_reuse(deck):
    """Misconception reuse, paired items, the why follow-up and predict items (Ambrose et al.,
    How Learning Works ch. 1 and 4; Zinsser, Writing to Learn ch. 11).
    - 'mis': tag(s) of the misconception an item's lures catch. One explanation rarely shifts it,
      so WARN when a tag sits on fewer than 3 items (variants count).
    - 'pair': id shared by two items that look alike but need different rules, or look different
      but share one. ERROR when a pair id is on one item; WARN when a math/science deck of 20+
      items has none.
    - 'why': follow-up mc {q?, choices, answer, explain?} asked after a right pick; the item is
      mastered only when the reason is right too. WARN (KEY-NO-WHY) when a topic of 5+ items has none.
    - WARN when a science deck of 15+ items has no predict item ('predict', 'what will happen')."""
    errs, mis, pairs, topics = [], {}, {}, {}
    qs = deck.get("questions", [])
    for i, q in enumerate(qs, 1):
        tags = q.get("mis", [])
        tags = [tags] if isinstance(tags, str) else tags
        for v in q.get("variants") or []:
            vt = v.get("mis", [])
            tags = tags + ([vt] if isinstance(vt, str) else vt)
        for t in tags:
            mis[t] = mis.get(t, 0) + 1
        if q.get("pair") is not None:
            pairs.setdefault(q["pair"], []).append(i)
        w = q.get("why")
        tp = topics.setdefault(q.get("topic", ""), [0, 0])
        tp[0] += 1
        if w is not None:
            if not isinstance(w, dict):
                errs.append(f"q{i}: 'why' must be an mc object with choices and answer")
            else:
                errs += check_item({**w, "type": "type" if w.get("accept") else "mc"}, f"q{i}.why")
                tp[1] += 1
    for t, n in mis.items():
        if n < 3:
            WARNS.append(f"MISCONCEPTION-ONCE: '{t}' is caught by {n} item(s); re-use it in 3+ items in new settings")
    for pid, items in pairs.items():
        if len(items) < 2:
            errs.append(f"pair '{pid}' is on one item (q{items[0]}); a pair needs two items")
    subj = (deck.get("realm") or deck.get("subject") or "").lower()
    if len(qs) >= 20 and not pairs and re.search(r"math|science|biology|chem|physic", subj):
        WARNS.append(f"{len(qs)} items and no 'pair': add two that look alike but need different rules")
    for t, (n, w) in topics.items():
        if n >= 5 and w == 0:
            WARNS.append(f"KEY-NO-WHY: topic '{t}' has {n} items and no 'why' follow-up; a lucky guess counts as mastered")
    if len(qs) >= 15 and re.search(r"science|biology|chem|physic", subj) and not any(
            re.search(r"\bpredict|what will happen|what happens (next|if)", q.get("q", ""), re.I) for q in qs):
        WARNS.append("science deck with no predict item: ask 'what will happen if...?' before the reason shows")
    return errs


PURPOSE = re.compile(r"(?<![a-z])(because|so you|so that|why|matters?|helps?|needs?|lets you|on the test|in order to)(?![a-z])", re.I)


def check_purpose(deck):
    """Next-action and why-line hints (GTD for Teens; Pink, Drive ch. 6 homework test).
    - WARN VAGUE-PRACTICE when `practice` is three words or fewer ("practice math"): name the skill
      and the form of practice, like a next action.
    - WARN NO-WHY-LINE when neither `intro` nor `practice` says why the run matters."""
    p = deck.get("practice")
    if isinstance(p, str) and len(p.split()) <= 3:
        WARNS.append(f"VAGUE-PRACTICE: '{p}' is too vague; name the skill and the form ('type the formula for each shape, then use it')")
    text = " ".join(str(deck.get(k, "")) for k in ("intro", "practice"))
    if not PURPOSE.search(text):
        WARNS.append("NO-WHY-LINE: intro and practice never say why this matters; add one line ('so you can ...', 'on Friday's test')")

TRAIT = re.compile(r"\b(smart|genius|gifted|clever|brilliant|a natural)\b", re.I)


PRAISE = re.compile(r"\b(great job|good job|well done|nice work|awesome|amazing|way to go|you got it|nailed it)\b", re.I)


def check_explain_praise(deck):
    """WARN FEEDBACK-MIXED-PRAISE when an `explain` line carries praise: the reason is task
    feedback, and praise mixed into it dilutes it (Hattie, Visible Learning for Teachers, ch. 7).
    Praise belongs in `win`, kept short and separate."""
    for i, q in enumerate(deck.get("questions", []), 1):
        m = PRAISE.search(q["explain"]) if isinstance(q.get("explain"), str) else None
        if m:
            WARNS.append(f"FEEDBACK-MIXED-PRAISE q{i}.explain: '{m.group(0)}' in the reason; keep explain to the why and put praise in win")


FILLER = frozenset("""a an the is are was were be been being it its this that these those they he she we you i of to in on at by for with from as and or so
thus hence because therefore since then than if when where which what who whom whose how do does did done has have had can will would should must may might
also just very too there here not no yes one ones your our their his her them answer answers correct right true false wrong option choice called call
known name named means mean meaning term word given following question ans ie eg""".split())
SIGN = r"(?:[+*/\u00d7\u00f7\u00b7\u2212^]|(?<=[\s\d])-(?=[\s\d]))"  # a hyphen inside a word is no minus
WORKING = re.compile(f"{SIGN}.*=|=.*{SIGN}")


def new_words(q):
    """Words of `explain` that stand in neither the question nor its answer, filler left out. None: cannot tell."""
    ans = q.get("answer")
    if isinstance(q.get("choices"), list):
        ans = [q["choices"][a] for a in (ans if isinstance(ans, list) else [ans])
               if isinstance(a, int) and 0 <= a < len(q["choices"])]
    else:
        ans = q.get("accept")
    if not ans or not isinstance(ans, list) or not isinstance(q.get("explain"), str) or not q["explain"].strip():
        return None
    plain = lambda s: html.unescape(re.sub(r"<[^>]+>", " ", str(s)))
    if WORKING.search(plain(q["explain"])):
        return None  # a worked line (8x + 6x = 14x) is a reason made of the question's own numbers

    def words(s):
        return {w.rstrip("s") or w for w in re.findall(r"[^\W\d_]+|\d+(?:[.,]\d+)*", plain(s).lower()) if w not in FILLER}

    have = words(" ".join([str(q.get("q", ""))] + [str(a) for a in ans]))
    same = lambda w: w in have or any(w[:6] == h[:6] or (min(len(w), len(h)) > 3 and (w.startswith(h) or h.startswith(w))) for h in have)
    return sorted(w for w in words(q["explain"]) if (len(w) > 1 or w.isdigit()) and not same(w))


def check_explain_bare(deck):
    """WARN EXPLAIN-BARE, one line for the deck, when reasons only say the question and its answer again. Feedback
    that gives a reason helps, the bare answer alone hardly does (Timmerman and Kruepke 2006, in Hattie, Visible
    Learning: The Sequel, ch. 14). An item with a `hook` or `elaborate` shows more than its `explain` and passes."""
    qs = deck.get("questions", [])
    bare = [f"q{i}" for i, q in enumerate(qs, 1)
            if isinstance(q, dict) and not q.get("hook") and not q.get("elaborate") and new_words(q) == []]
    if bare:
        WARNS.append(f"EXPLAIN-BARE {', '.join(bare)}: {len(bare)} of {len(qs)} reasons add no word to the question and its answer; "
                     "say why it is so, what the near miss gets wrong, or add a `hook`")


COMPARE = re.compile(
    r"\bwhich (method|rule|strategy|formula|operation|tool|step|law|process|idea|fits|of these|part)\b"
    r"|\bwhich (is |was |are )?(bigger|smaller|faster|slower|larger|longer|shorter|heavier|lighter|older|younger|stronger|weaker|better|worse|more|less|higher|lower|warmer|colder)\b|\bwhat kind of (problem|question)\b|\bdifference between\b|\btell .{1,30} apart\b"
    r"|\bhow (is|are) .{1,40} (different|alike|similar)\b|\b(how|what)\b.{0,40}\bdiffers?\b"
    r"|\bcompare\b.{0,40}\b(with|and)\b|\b(alike|in common|both|vs\.?|versus)\b|^\s*sort each\b"
    r"|\b\w+,?\s+or\s+(not\b|no\b|an? \w+|the \w+|\w+)\s*\??\s*$", re.I)


def check_compare(deck):
    """WARN COMPARE-ITEM when a deck mixes 2+ topics but no question asks the child to choose
    or contrast between them: the shuffle mixes topics, yet picking which idea fits is the
    skill interleaving trains (Oakley, A Mind for Numbers, ch. 4). Mark one with "compare": true
    or word it as a choice ("which rule fits...", "how is X different from Y")."""
    qs = deck.get("questions", [])
    topics = {q.get("topic") for q in qs if q.get("topic")}
    if len(topics) < 2:
        return
    for q in qs:
        if q.get("compare") or COMPARE.search(str(q.get("q", ""))):
            return
    WARNS.append(f"COMPARE-ITEM: {len(topics)} topics but no question asks which idea fits or how they differ; add one (or set 'compare': true)")


def check_praise(deck):
    """Warn on praise for traits ('you're so smart') in text the child reads; praise effort,
    strategy and fixing a miss instead (Make It Stick ch. 7)."""
    for i, q in enumerate(deck.get("questions", []), 1):
        for k in ("win", "explain", "scene"):
            m = TRAIT.search(q[k]) if isinstance(q.get(k), str) else None
            if m:
                WARNS.append(f"q{i}.{k}: praises a trait ('{m.group(0)}'); praise effort or the fix instead")
    for k in ("intro", "practice"):
        if isinstance(deck.get(k), str) and TRAIT.search(deck[k]):
            WARNS.append(f"{k}: praises a trait; praise effort or the fix instead")
    for k in ("feats", "badges", "titles"):
        v = deck.get(k)
        items = v.items() if isinstance(v, dict) else enumerate(v) if isinstance(v, list) else []
        for key, it in items:
            nm = it.get("name") if isinstance(it, dict) else it
            if isinstance(nm, str):
                why = name_problem(nm)
                if why:
                    WARNS.append(f"{k}.{key}: name '{nm}' {why}")


# Reward names are read like praise (Kapp, The Gamification of Learning and Instruction, ch. 10):
# no trait words, no mocking a miss; a near-miss award says "almost" kindly.
MOCK = re.compile(r"\b(fail(s|ed|ure)?|loser|blew( it)?|noob|n00b|dumb|stupid|clumsy|butterfingers|scrub|"
                  r"worst|pathetic|useless|slowpoke|try ?hard)\b", re.I)


def name_problem(name):
    m = TRAIT.search(name)
    if m:
        return f"praises a trait ('{m.group(0)}'); name the effort or strategy instead"
    m = MOCK.search(name)
    if m:
        return f"mocks the player ('{m.group(0)}'); word a near miss as encouragement"
    return None


NAME_LIT = re.compile(r"""\b(name|title|badge|feat|label)\s*:\s*(['"`])((?:(?!\2).){1,60})\2""")


def lint_names(text):
    """Feat, badge and title names in an engine file: string literals after name:, title:,
    badge:, feat: or label: keys. Returns (line, name, problem) for each bad one."""
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        for m in NAME_LIT.finditer(line):
            why = name_problem(m.group(3))
            if why:
                hits.append((n, m.group(3), why))
    return hits


def names(argv):
    root = HERE.parent / "templates"
    files = [Path(a) for a in argv] or sorted(root.glob("*.html")) + [root / "kit.js"]
    total = found = 0
    for f in files:
        text = f.read_text(encoding="utf-8")
        found += sum(1 for _ in NAME_LIT.finditer(text))
        for n, nm, why in lint_names(text):
            total += 1
            print(f"WARN {f.name}:{n}: '{nm}' {why}")
    print(f"{len(files)} files, {found} names read, {total} reward-name warnings")
    return 0


STD_CODE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.()/: -]{0,39}$")


def std_codes(v):
    """A 'standards' value: one string of comma-separated codes or a list of codes. None if malformed."""
    if isinstance(v, str):
        v = v.split(",")
    if not isinstance(v, list) or not all(isinstance(c, str) for c in v):
        return None
    return [c.strip() for c in v]


def check_standards(deck):
    """Optional 'standards' (state or national standard codes such as '7.13(D)' or 'CCSS.MATH.7.RP.A.2'):
    a deck default, replaced per question by the question's own key. The game ignores it; a grade
    tracker can copy it onto skills. Fails on an empty or malformed code or a code repeated in one
    value; WARN STANDARDS-PARTIAL when questions carry codes, the deck has no default and some have
    none. Sets deck['_std'] = (codes, covered, total) for the summary line.
    harvestwright: sq-teks https://github.com/m4bwav/studyquest/pull/145 tier - 2026-12-03"""
    errs, used = [], set()

    def read(v, tag):
        cs = std_codes(v)
        if cs is None:
            errs.append(f"{tag}: 'standards' must be a string of comma-separated codes or a list of strings")
            return []
        for c in cs:
            if not STD_CODE.match(c):
                errs.append(f"{tag}: standards code {c!r} is empty or malformed (letters, digits, . ( ) - / : only)")
        dup = sorted({c for c in cs if cs.count(c) > 1})
        if dup:
            errs.append(f"{tag}: standards code repeated: {', '.join(dup)}")
        return cs

    qs = deck.get("questions", [])
    base = read(deck["standards"], "deck") if "standards" in deck else []
    own = any("standards" in q for q in qs)
    covered = 0
    for i, q in enumerate(qs, 1):
        cs = read(q["standards"], f"q{i}") if "standards" in q else base
        used.update(cs)
        covered += bool(cs)
    if own and not base and covered < len(qs):
        WARNS.append(f"STANDARDS-PARTIAL: {covered}/{len(qs)} questions carry standards codes and the deck has "
                     "no default; add a deck 'standards' or code the rest")
    if base or own:
        deck["_std"] = (len(used), covered, len(qs))
    return errs


def check_session(deck):
    """Optional 'session': questions a day before the game suggests stopping (5 to 200), counted per
    calendar day across every studywright game in the browser, misses included.
    harvestwright: sq-session-budget https://github.com/m4bwav/studyquest/pull/147 tier - 2026-12-03"""
    v = deck.get("session")
    if v is None or (type(v) is int and 5 <= v <= 200):
        return []
    return ["'session' must be a whole number of questions a day, 5 to 200 (about 30 is an hour)"]


def check_stuck_break(deck):
    """Optional break card with a return alarm and per-question re-teach text (Oakley, Sejnowski and
    McConville, Learning How to Learn, ch. 2-3). 'break_every': answered questions between breaks (5 to 60);
    'break_minutes': break length (1 to 15, default 5); per-question 'reteach': a non-empty string shown when
    the child says the example did not make sense. Silent when absent."""
    errs = []
    v = deck.get("break_every")
    if v is not None and not (type(v) is int and 5 <= v <= 60):
        errs.append("'break_every' must be a whole number of questions, 5 to 60 (about 15 for a 7th grader, 5 for young children)")
    v = deck.get("break_minutes")
    if v is not None and not (type(v) in (int, float) and 1 <= v <= 15):
        errs.append("'break_minutes' must be 1 to 15 (about 5 to 10)")
    if "break_minutes" in deck and "break_every" not in deck:
        errs.append("'break_minutes' does nothing without 'break_every'")
    for i, q in enumerate(deck.get("questions", []), 1):
        r = q.get("reteach")
        if r is not None and (not isinstance(r, str) or not r.strip()):
            errs.append(f"q{i}: 'reteach' must be a non-empty string")
    return errs


def check_preview(deck):
    """Optional lesson 'preview' (picture walk, Learning How to Learn, ch. 1, 3): {"seconds": 60-120,
    "look": [1-6 short strings: titles, pictures, bold words to spot], "question": one end question}."""
    p = deck.get("preview")
    if p is None:
        return []
    if not isinstance(p, dict) or not (p.get("look") or p.get("question")):
        return ["'preview' must be an object with 'look' (list) and/or 'question'"]
    errs = []
    s = p.get("seconds")
    if s is not None and not (type(s) is int and 60 <= s <= 120):
        errs.append("preview.seconds must be 60 to 120 (a picture walk is one to two minutes)")
    lk = p.get("look")
    if lk is not None and (not isinstance(lk, list) or not 1 <= len(lk) <= 6 or not all(isinstance(x, str) and x.strip() for x in lk)):
        errs.append("preview.look must be a list of 1 to 6 non-empty strings")
    qn = p.get("question")
    if qn is not None and (not isinstance(qn, str) or not qn.strip()):
        errs.append("preview.question must be a non-empty string")
    return errs


def check_objectives(deck):
    """Optional deck key 'objectives' (list of short strings) and per-question 'objective'.
    Fails when an objective has no question or a question names an unknown objective."""
    objs = deck.get("objectives")
    if objs is None:
        return []
    if not isinstance(objs, list) or not all(isinstance(o, str) and o for o in objs):
        return ["'objectives' must be a list of non-empty strings"]
    errs, hit = [], {o: 0 for o in objs}
    for i, q in enumerate(deck.get("questions", []), 1):
        o = q.get("objective")
        if o is None:
            continue
        if o not in hit:
            errs.append(f"q{i}: objective '{o}' is not in the deck's 'objectives' list")
        else:
            hit[o] += 1
    errs += [f"objective '{o}' has no question that tests it" for o, n in hit.items() if n == 0]
    return errs


def record_md(r):
    h = r.get("hero") or {}
    total = r["questions_total"]
    L = [f"# {r['title']} - {r['finished'][:16].replace('T', ' ')}", "",
         f"- Deck: `{r['deck']}`" + (f" (follow-up to `{r['follows']}`)" if r.get("follows") else ""),
         f"- Area: {r.get('area')}; hero: {h.get('name')} the {h.get('cls')} ({h.get('xp')} XP total)",
         f"- First-try score: **{r['score_first_try']}%** ({total - len(r['first_try_misses'])}/{total}); "
         f"best streak {r['best_streak']}; {r['answers']} answers to master all", ""]
    if r["first_try_misses"]:
        L += ["## Missed on first try", ""]
        for m in r["first_try_misses"]:
            tries = "; ".join(f"'{t['given']}' {'ok' if t['ok'] else 'wrong'}" for t in m.get("tries") or [])
            L.append(f"- [{m.get('topic', '')}] {m.get('q', '')} -> **{m.get('answer', '')}**" + (f" (tries: {tries})" if tries else ""))
    else:
        L.append("Perfect first-try run.")
    if r.get("lucky_guesses"):
        L += ["", "Right pick, wrong reason: " + "; ".join(r["lucky_guesses"])]
    if r.get("wrapper"):
        L += ["", "Think-back: " + "; ".join(f"{k}: {v}" for k, v in r["wrapper"].items())]
    if r.get("unseen"):
        L += ["", f"Not reached ({len(r['unseen'])} of {r.get('deck_total')}): " + "; ".join(sorted({u.get('topic', '') for u in r["unseen"]}))]
    if r.get("mode") == "world":
        L += ["", f"Open world: {r.get('elapsed_sec', 0) // 60} min, {r.get('steps_walked')} steps, {r.get('tiles_mapped')} new tiles mapped; "
              f"regions in order: {', '.join(r.get('regions_visited') or [])}; signposts read: {', '.join(r.get('notes_read') or []) or 'none'}"]
        if r.get("bought"):
            L += ["", "Bought from merchants: " + ", ".join(f"{b.get('item')} ({b.get('price')} gold)" for b in r["bought"])]
    return "\n".join(L) + "\n"


def check_warmup(r):
    """Warn when a filed record's first-try misses - the list that becomes next session's
    live day-2 warm-up (game.html serves them first, title screen names the count) - run past
    about 4 items. Cowan (2001) puts working memory nearer four items than Miller's 7+-2,
    which fits a short list shown mid-game better."""
    n = len(r.get("first_try_misses") or [])
    if n > 4:
        WARNS.append(f"WARMUP-OVER-4 {r.get('deck', '?')}: day-2 warm-up list has {n} items, "
                      "more than about 4 (Cowan 2001); split the rest into a follow-up deck")


def records(argv):
    src = Path(argv[argv.index("--from") + 1]) if "--from" in argv else Path.home() / "Downloads"
    dst = Path(argv[argv.index("--to") + 1]) if "--to" in argv else Path("records")
    new = 0
    for f in sorted(src.glob("studywright-*.json")):
        try:
            r = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        rs = r.get("records", []) if r.get("studywright_records") else [r] if r.get("studywright_record") else []
        for r in rs:
            d = dst / r["deck"]
            base = r["finished"][:16].replace(":", "-").replace("T", "-")
            if (d / f"{base}.json").exists():
                continue
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{base}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
            (d / f"{base}.md").write_text(record_md(r), encoding="utf-8", newline="\n")
            check_warmup(r)
            new += 1
    rows = []
    for j in sorted(dst.glob("*/*.json")):
        try:
            r = json.loads(j.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if not (isinstance(r, dict) and r.get("studywright_record")):
            continue  # other JSON kept beside the records (e.g. banned-sets.json)
        miss =", ".join(sorted({m["topic"] for m in r["first_try_misses"]})) or "-"
        hero = (r.get("hero") or {}).get("name", "")
        rows.append(f"| {r['finished'][:10]} | [{r['title']}]({j.parent.name}/{j.stem}.md) | {hero} | {r['score_first_try']}% | {miss} |")
    if rows:
        (dst / "INDEX.md").write_text(
            "# Study records\n\nOne row per finished game. Each linked file lists the questions missed on the first try "
            "and what was typed. Write the next follow-up deck from the missed topics.\n\n"
            "| Date | Game | Hero | First try | Missed topics |\n|---|---|---|---|---|\n" + "\n".join(rows) + "\n",
            encoding="utf-8", newline="\n")
    for w in WARNS:
        print("WARN", w)
    print(f"filed {new} new record(s); {len(rows)} listed in {dst / 'INDEX.md'}")
    return 0


WORLD_BIOMES = ["town", "wild", "lab", "forest", "mill", "farm", "ranch", "cave", "desert", "kennel", "hive"]
WORLD_MAX_SITES = 20  # studyquest: 1 to 20 questions per region
WORLD_MIN_OPEN = 5    # studyquest: a walled region must be 6th or later


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "region"


def fold_quest_keys(q):
    """studyquest's world engine has no why/hook/elaborate: keep their teaching.
    why -> one more mc variant (the reason gets asked when the item returns);
    hook and elaborate -> appended to explain (shown after every answer)."""
    q = dict(q)
    why = q.pop("why", None)
    if q.pop("ordered", None):                          # the world page shuffles choices, so number the lines
        q["choices"] = [f"Line {i}: {x}" for i, x in enumerate(q["choices"], 1)]
    if q.pop("mend", None) and why.get("accept"):
        q["variants"] = list(q.get("variants", [])) + [{"q": why["q"], "type": "type", "accept": why["accept"]}]
    elif isinstance(why, dict) and why.get("choices"):
        q["variants"] = list(q.get("variants", [])) + [{"q": why.get("q", "Why?"), "choices": why["choices"],
                                                         "answer": why.get("answer", 0),
                                                         "explain": why.get("explain", q.get("explain", ""))}]
    for k, lead in (("hook", "Memory hook: "), ("elaborate", "")):
        v = q.pop(k, None)
        if isinstance(v, str) and v.strip():
            q["explain"] = (q.get("explain", "") + " " + lead + v.strip()).strip()
    return q


def to_world(deck, hall_topic=None, hall_name=None, boss="guardian"):
    """A checked quest deck -> a studyquest world deck draft: one region per topic (in
    sheet order, split at 20), padded to 5 open regions, then a walled hall ("tower")
    holding hall_topic (default: the last topic), locked by every open region's key but one."""
    qs = [fold_quest_keys(q) for q in deck["questions"]]
    topics = list(dict.fromkeys(q.get("topic", "Questions") for q in qs))
    hall_topic = hall_topic or topics[-1]
    if hall_topic not in topics:
        raise ValueError(f"hall topic '{hall_topic}' is not a topic in the deck (topics: {', '.join(topics)})")
    if len(topics) < 2:
        raise ValueError("need 2+ topics: one or more for the open land, one for the hall")
    groups = []
    for t in topics:
        if t == hall_topic:
            continue
        g = [q for q in qs if q.get("topic", "Questions") == t]
        for i in range(0, len(g), WORLD_MAX_SITES):
            groups.append([t, g[i:i + WORLD_MAX_SITES]])
    while len(groups) < WORLD_MIN_OPEN:
        big = max(range(len(groups)), key=lambda i: len(groups[i][1]))
        t, g = groups[big]
        if len(g) < 2:
            raise ValueError(f"too few questions outside the hall to fill {WORLD_MIN_OPEN} regions")
        h = len(g) // 2
        groups[big:big + 1] = [[t, g[:h]], [t + " II", g[h:]]]
    if len(groups) > 8:
        raise ValueError(f"{len(groups)} open regions; studyquest has room for 8 plus the hall: merge topics")
    hall_qs = [q for q in qs if q.get("topic", "Questions") == hall_topic]
    if len(hall_qs) > WORLD_MAX_SITES:
        raise ValueError(f"hall topic has {len(hall_qs)} questions; the hall holds {WORLD_MAX_SITES}")
    regions, out_qs, used = [], [], set()
    for i, (t, g) in enumerate(groups):
        rid = slug(t)
        while rid in used:
            rid += "-2"
        used.add(rid)
        regions.append({"id": rid, "name": t, "biome": WORLD_BIOMES[i % len(WORLD_BIOMES)],
                        "teach": [q["explain"] for q in g[:3]]})
        out_qs += [{"r": rid, **q} for q in g]
    hid = slug(hall_name or "tower")
    while hid in used:
        hid += "-2"
    regions.append({"id": hid, "name": hall_name or f"Tower of {hall_topic}", "biome": "hall",
                    "walls": True, "locked": len(groups) - 1, "hall": True, "boss": boss,
                    "teach": [q["explain"] for q in hall_qs[:3]]})
    out_qs += [{"r": hid, **q} for q in hall_qs]
    out = {k: v for k, v in deck.items() if k != "questions"}
    out["mode"] = "world"
    out["regions"] = regions
    out["questions"] = out_qs
    return out


def toworld(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
    deck = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    errs = check(deck)
    for e in errs:
        print("ERROR", e)
    if errs:
        return 1
    try:
        out = to_world(deck, opt("--hall-topic"), opt("--hall-name"), opt("--boss") or "guardian")
    except ValueError as e:
        print("ERROR", e)
        return 1
    Path(argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {argv[1]}: {len(out['regions'])} regions, {len(out['questions'])} questions; "
          "now rename regions, pick biomes, write each signpost's teach lines from the sheet, "
          "then run studyquest's `python tools/sq.py check` and `build`")
    return 0


def main(argv):
    if argv and argv[0] == "records":
        return records(argv[1:])
    if argv and argv[0] == "toworld":
        return toworld(argv[1:])
    if argv and argv[0] == "names":
        return names(argv[1:])
    if len(argv) < 2 or argv[0] not in ("check", "build"):
        print(__doc__)
        return 2
    deck = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    errs = check(deck)
    check_xdeck(deck, argv[1])
    for e in errs:
        print("ERROR", e)
    for w in WARNS:
        print("WARN", w)
    if errs:
        return 1
    lesson = deck.get("mode") == "lesson"
    if lesson:
        print(f"ok: lesson, {len(deck['map'])} stages, skills: {', '.join(deck['skills'])}")
    else:
        n = len(deck["questions"])
        topics = sorted({q.get("topic", "") for q in deck["questions"]})
        print(f"ok: {n} questions, topics: {', '.join(topics)}")
        if "_std" in deck:
            print("standards: {} codes, {}/{} questions covered".format(*deck["_std"]))
    deck.pop("_std", None)
    if argv[0] == "build":
        page = (LESSON if lesson else TEMPLATE).read_text(encoding="utf-8")
        data = json.dumps(deck, ensure_ascii=False).replace("</", "<\\/")
        kit = (HERE.parent / "templates" / "kit.js").read_text(encoding="utf-8")
        if deck.get("glossary"):
            kit += "\n" + (HERE.parent / "templates" / "glossary.js").read_text(encoding="utf-8")
        page = page.replace("/*__KIT__*/", kit)
        page = (page.replace("__TITLE__", html.escape(deck["title"]))
                    .replace("__ACCENT__", deck.get("accent", "#7aa2ff"))
                    .replace("__DECK__", data))
        Path(argv[2]).write_text(page, encoding="utf-8", newline="\n")
        print("wrote", argv[2])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
