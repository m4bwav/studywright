import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import sw

Q = {"q": "x", "choices": ["a", "b", "c"], "answer": 0, "explain": "e"}


def run(because, **more):
    sw.WARNS.clear()
    return sw.check_item({**Q, "because": because, **more}, "q1"), list(sw.WARNS)


def test_absent_or_full_is_silent():
    sw.WARNS.clear()
    assert sw.check_item(dict(Q), "q1") == [] and sw.WARNS == []
    assert run([None, "b looks like a", "c is older"]) == ([], []) and run(["", "b", "c"]) == ([], [])


def test_a_gap_warns_and_names_the_choice():
    errs, warns = run([None, "b looks like a", " "])
    assert errs == [] and len(warns) == 1 and "no line for choice 2:" in warns[0]


def test_a_line_about_the_student_warns():
    for b in ("student confuses melting with freezing", "Students assume it", "Thinks energy is lost", "misconception that it vanishes", "The student forgets the sign", "confuses b with a"):
        assert run([None, b, "c"])[1] and "talks about the student" in run([None, b, "c"])[1][0], b
    for b in ("Freezing needs cold, and the car was hot.", "You thought of the other sign.", "Mistaking is human.", "think of ice", "This confuses heat with speed.", "Assembly is in the First Amendment too.", "Kidneys clean the blood."):
        assert run([None, b, "c"]) == ([], []), b


def test_malformed_fails():
    for bad in ("abc", None, {"a": 1}, ["x"], [None, 5, "c"], [None, "b", "c", "d"]):
        assert "as long as 'choices'" in run(bad)[0][0], bad
    assert "right answer" in run(["why a", "b", "c"])[0][0]
    assert sw.check_item({"q": "x", "type": "type", "accept": ["a"], "because": []}, "q1")


def test_a_bad_answer_index_is_no_crash():
    for a in (None, 9, "0", -1):
        assert any("answer must index" in e for e in run([None, "b", "c"], answer=a)[0])


def test_the_page_shows_it_on_a_miss_and_keeps_it_out_of_variants():
    g = (Path(__file__).parent.parent / "templates" / "game.html").read_text(encoding="utf-8")
    assert "{...b,because:null,ordered:null,...v," in g  # a variant has other choices: the list of the first wording does not fit
    ans = g[g.index("function answer("):g.index("function levelUp(")]
    assert "const bc=!ok&&" in ans and ans.index("You picked <b>") < ans.index(":q.explain}</p>")


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
