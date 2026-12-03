# harvestwright: sq-teks https://github.com/m4bwav/studyquest/pull/145 tier - 2026-12-03
# harvestwright: sq-session-budget https://github.com/m4bwav/studyquest/pull/147 tier - 2026-12-03
import json, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import sw

HERE = Path(__file__).parent


def deck(**kw):
    d = {"questions": [{"q": f"q{i}"} for i in range(4)]}
    d.update(kw)
    return d


def run(d):
    sw.WARNS.clear()
    return sw.check_standards(d), list(sw.WARNS)


def test_deck_default_covers_all():
    d = deck(standards="7.13(D), 7.2(E)")
    e, w = run(d)
    assert e == [] and w == [] and d["_std"] == (2, 4, 4)


def test_question_override_and_list():
    d = deck(standards="7.13(D)")
    d["questions"][0]["standards"] = ["CCSS.MATH.7.RP.A.2"]
    e, _ = run(d)
    assert e == [] and d["_std"] == (2, 4, 4)


def test_bad_codes_fail():
    d = deck()
    d["questions"][0]["standards"] = "7.1(B), 7.1(B)"
    d["questions"][1]["standards"] = ["", "a;b"]
    d["questions"][2]["standards"] = 7
    e, w = run(d)
    assert len(e) == 4 and len(w) == 1 and w[0].startswith("STANDARDS-PARTIAL: 2/4")


def test_no_standards_quiet():
    d = deck()
    assert run(d) == ([], []) and "_std" not in d


def test_session_range():
    assert sw.check_session({}) == [] and sw.check_session({"session": 30}) == []
    for v in (3, 201, 30.5, "30", True):
        assert len(sw.check_session({"session": v})) == 1


def test_built_page_stops_at_budget():
    src = json.loads((HERE.parent / "decks" / "sample-states-of-matter.json").read_text(encoding="utf-8"))
    src["session"] = 12
    with tempfile.TemporaryDirectory() as t:
        dk, page = Path(t) / "d.json", Path(t) / "d.html"
        dk.write_text(json.dumps(src), encoding="utf-8")
        assert sw.main(["build", str(dk), str(page)]) == 0
        out = subprocess.run(["node", str(HERE / "verify_session.js"), str(page)], capture_output=True, text=True).stdout
    assert out.strip() == "budget 12: stop after 12; second game 0; next day 12", out


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
