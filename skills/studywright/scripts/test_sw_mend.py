# harvestwright: seale-colin-thinking-like-a-lawyer Seale, Thinking Like a Lawyer (2nd ed.), ch. 8 tier A 2027-01-01
import json, re, shutil, subprocess, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parent))
import sw

HERE = Path(__file__).parent
M = {"topic": "t", "q": "Which line is wrong?", "type": "mend", "lines": ["2x + 8 = 20", "2x = 10", "x = 5"], "wrong": 1, "fix": ["2x = 12"], "explain": "20 minus 8 is 12."}


def test_mend_becomes_a_pick_and_a_fix():
    q, errs = sw.mend_item(M, "q1")
    assert errs == [] and q["type"] == "mc" and q["ordered"] and q["choices"] == M["lines"] and q["answer"] == 1
    assert q["because"][1] is None and "comes after" in q["because"][0] and "higher up" in q["because"][2]
    assert q["why"]["accept"] == ["2x = 12"] and "<b>2x = 10</b>" in q["why"]["q"] and "lines" not in q
    assert sw.mend_item({**M, "fix": "2x = 12"}, "q1") == (q, [])
    q, errs = sw.mend_item({**M, "fix": {"choices": ["2x = 12", "2x = 28"], "answer": 0}}, "q1")
    assert errs == [] and q["why"]["answer"] == 0 and "accept" not in q["why"]


def test_malformed_mend_fails():
    for bad in ({"lines": None}, {"lines": ["a"]}, {"lines": ["a", ""]}, {"lines": "abc"}, {"wrong": 3}, {"wrong": -1}, {"wrong": "1"}, {"wrong": True}, {"wrong": None},
                {"fix": None}, {"fix": []}, {"fix": ""}, {"fix": [5]}, {"lines": M["lines"] + ["2x=12"]}, {"fix": ["2X=10"]}, {"fix": {"choices": ["2x = 10", "2x = 12"], "answer": 0}}):
        assert sw.mend_item({**M, **bad}, "q1")[1], bad


def deck(**more):
    qs = [{"topic": "t", "q": f"Q{i}?", "choices": ["aa", "bb"], "answer": 0, "explain": "because it is so"} for i in range(8)]
    return {"id": "d", "title": "T", "subject": "Math", "intro": "i", "questions": qs + [{**M, **more}]}


def test_check_takes_it_and_looks_into_the_fix(tmp_path):
    d = deck()
    sw.WARNS.clear()
    assert sw.check(d) == [] and d["questions"][8]["type"] == "mc" and not [w for w in sw.WARNS if w.startswith("q9")]
    assert sw.check(deck(fix={"choices": ["x"], "answer": 0})) and sw.check(deck(fix={"choices": ["x", "y"], "answer": 7}))
    assert sw.check(deck(lines=["a", "a", "b"]))
    assert sw.check(deck(fix={"choices": None, "answer": 0})) and sw.check(deck(fix={"choices": [1, 2], "answer": 0}))
    assert sw.mend_item({**M, "lines": ["a<b and b>c", "x<sup>2</sup>", "c < d"]}, "q")[0]["choices"] == ["a&lt;b and b>c", "x<sup>2</sup>", "c < d"]
    d = deck(); d["questions"][0]["variants"] = [M]
    assert any("unknown type mend" in e for e in sw.check(d))      # a whole item only, not a wording or a step
    w = sw.fold_quest_keys(sw.mend_item(M, "q")[0])
    assert w["choices"][1] == "Line 2: 2x = 10" and w["variants"][0]["accept"] == ["2x = 12"] and not {"mend", "ordered", "why"} & set(w)


def page_functions():
    t = (HERE.parent / "templates" / "game.html").read_text(encoding="utf-8")
    return t[t.index("function norm("):t.index("// ---------- hero (persists")]


CASES = [("-5", "5", 0), ("5", "-5", 0), ("-5", "\u22125", 1), ("x = -5", "x=-5", 1), ("x = -5", "x = 5", 0), ("2x = 12", "2x = 10", 0), ("2x = 12", "2x=12", 1), ("3/4", "3 4", 0), ("3/4", "3 / 4", 1),
         ("2.4", "2 4", 0), ("2.4", "2.40", 1), ("0.5", ".5", 1), ("77, 59, 44", "77 59 44", 1), ("77, 59, 44", "77 59 45", 0), ("1,200", "1200", 1), ("$15", "15", 1), ("60", "60\u00b0", 1), ("10", "10%", 1),
         ("1803-1804", "1803 1804", 1), ("carbon-14", "Carbon 14", 1), ("carbon-14", "carbon-12", 0), ("July 4, 1776", "jully 4, 1776", 1), ("July 4, 1776", "July 4, 1778", 0), ("Article 5", "Article 6", 0),
         ("(3, 4)", "3, 4", 1), ("(3, -4)", "(3, 4)", 0), ("2(x+3)", "2 (x + 3)", 1), ("2(x+3)", "2(x + 3)", 1), ("2(x+3)", "2x+3", 0), ("x\u00b2", "x^2", 1), ("H\u2082O", "h2o", 1), ("2x - 5", "2x-5", 1), ("2x - 5", "2x+5", 0),
         ("5", "5.", 1), ("15 million", "15 milion", 1), ("15 million", "16 million", 0), ("x > 5", "x < 5", 0), ("18", "", 0), ("reproduce", "reproduse", 1), ("reproduce", "regrow", 0), ("1776", "1776!", 1), ("123456", "123457", 0),
         # what a tablet writes for the same answer: no space before a unit, its own signs, a plus in front
         ("12 cm", "12cm", 1), ("12cm", "12 cm", 1), ("12 cm", "12 mm", 0), ("mass 5 kg", "mass 5 g", 0), ("10x", "10 x", 1), ("2H2O", "2 H2O", 1), ("3:45 pm", "3:45 p.m.", 1), ("3:45", "3:54", 0), ("5", "+5", 1), ("-5", "+5", 0), ("5 + 3", "53", 0), ("5", "= 5", 1),
         ("1/2", "\u00bd", 1), ("1 1/2", "1\u00bd", 1), ("1 1/2", "11/2", 0), ("x >= 3", "x \u2265 3", 1), ("x \u2264 3", "x \u2265 3", 0), ("\u221a16", "16", 0), ("3 x 10^4", "3\u00d710\u2074", 1), ("3 x 4", "34", 0), ("45%", "45 percent", 1), ("72\u00b0F", "72 degrees F", 1),
         ("SO4^2-", "SO\u2084\u00b2\u207b", 1), ("x^2 + 3", "x^2+3", 1), ("x^2 + 3", "x2 + 3", 0), ("2H2 + O2 -> 2H2O", "2H2 + O2 \u2192 2H2O", 1)]


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_typed_figures_count_sign_and_digit(tmp_path):
    js = tmp_path / "t.js"
    js.write_text(page_functions() + f"\nconst C={json.dumps(CASES)};console.log(JSON.stringify(C.filter(([a,v,w])=>typedOk({{accept:[a]}},v)!==!!w)))", encoding="utf-8")
    assert json.loads(subprocess.run(["node", str(js)], capture_output=True, text=True, encoding="utf-8", timeout=60).stdout) == []


def test_the_page_keeps_the_lines_in_order_and_types_the_fix():
    t = (HERE.parent / "templates" / "game.html").read_text(encoding="utf-8")
    assert "order=q.ordered?ids:shuffle(ids)" in t and "type:b.why.accept?'type':'mc'},mend:b.mend" in t and "because:null,ordered:null,...v" in t
