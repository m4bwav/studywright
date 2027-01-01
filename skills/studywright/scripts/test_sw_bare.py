import json, re, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import sw

GAME = Path(__file__).resolve().parent.parent / "templates" / "game.html"


def item(q, answer, explain, **more):
    return {"q": q, "choices": [answer, "something else"], "answer": 0, "explain": explain, **more}


def run(*qs):
    sw.WARNS.clear()
    sw.check_explain_bare({"questions": list(qs)})
    return list(sw.WARNS)


Q = "What force pulls rain down?"


def test_restated_answer_warns_once_for_the_deck():
    w = run(item(Q, "gravity", "Gravity."), item(Q, "gravity", "Gravity tugs on every drop, so clouds lose water."),
            item(Q, "gravity", "The answer is A: gravity pulls the rain down."))
    assert len(w) == 1 and "q1, q3: 2 of 3" in w[0]


def test_typed_answer_and_word_forms():
    assert run({"q": "Plants ______ water as vapor.", "type": "type", "accept": ["release", "releases"], "explain": "<b>Releasing</b> vapor: plants release water."})
    assert not run({"q": "Plants ______ water as vapor.", "type": "type", "accept": ["release"], "explain": "Leaves have tiny holes that open in light."})


def test_a_worked_line_is_a_reason():
    assert not run(item("Angles 8x, 6x and 6x make 180. Combined?", "20x = 180", "8x + 6x + 6x = 20x, so 20x = 180."))
    assert not run(item("3, 5 and 7: the mean?", "5", "15 / 3 = 5"))


def test_a_number_that_is_new_counts():
    assert not run(item("How many protons has carbon?", "6", "It is number 12 by mass: 6 and 6."))
    assert run(item("How many protons has carbon?", "6", "Carbon has 6 protons."))


def test_hook_or_elaborate_passes():
    assert not run(item(Q, "gravity", "Gravity.", hook="Drop a ball: same pull."))
    assert not run(item(Q, "gravity", "Gravity.", elaborate="What else does it pull?"))


def test_odd_items_are_left_alone():
    for q in ({}, {"explain": 3}, {"explain": "Gravity."}, item(Q, "gravity", ""), {**item(Q, "gravity", "Gravity."), "answer": 9},
              {**item(Q, "gravity", "Gravity."), "answer": "0"}, {**item(Q, "gravity", "Gravity."), "choices": "ab"}, "text"):
        assert run(q) == [], q


def test_answer_list_and_other_alphabets():
    assert run({"q": "Which two are gases?", "choices": ["oxygen", "iron", "helium"], "answer": [0, 2], "explain": "Oxygen and helium are gases."})
    assert run(item("Столица Франции?", "Париж", "Париж."))
    assert not run(item("Столица Франции?", "Париж", "Город на Сене."))


def test_sample_deck_reasons_all_bare():
    deck = json.loads((GAME.parent.parent / "decks" / "sample-states-of-matter.json").read_text(encoding="utf-8"))
    assert not run(*deck["questions"])
    for q in deck["questions"]:
        q.pop("hook", None), q.pop("elaborate", None)
        q["explain"] = "The answer is " + str(q["accept"][0] if q.get("type") == "type" else q["choices"][q["answer"]]) + "."
    n = sum(sw.new_words(q) is not None for q in deck["questions"])
    w = run(*deck["questions"])
    assert n and f": {n} of {len(deck['questions'])}" in w[0]


def next_step(topics):
    node = shutil.which("node")
    if not node:
        return None
    page = GAME.read_text(encoding="utf-8")
    code = page[page.index("function nextStep("):page.index("function finishScreen(")]
    r = subprocess.run([node, "-e", code + f";process.stdout.write(nextStep({json.dumps(topics)}))"], capture_output=True, encoding="utf-8", timeout=30)
    assert r.returncode == 0, r.stderr
    return r.stdout


def test_finish_screen_names_one_next_step():
    assert "${nextStep(topics)}" in GAME.read_text(encoding="utf-8")
    if next_step({}) is None:
        return
    assert "outside the sheet" in next_step({})
    two = next_step({"Ice": [1], "Steam": [1, 2], "Fog": [1, 2]})
    assert re.search(r"<b>Steam</b>", two) and "Ice" not in two and "Fog" not in two
    assert "questions above" in next_step({"Other": [1]})


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
