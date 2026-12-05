import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import sw

Q = {"q": "x", "choices": ["a", "b", "c"], "answer": 0, "explain": "e"}

def test_absent_is_silent():
    sw.WARNS.clear()
    assert sw.check_item(dict(Q), "q1") == [] and sw.WARNS == []

def test_valid_kinds_pass():
    assert sw.check_item({**Q, "kinds": [None, "concept", "slip"]}, "q1") == []

def test_wrong_length_fails():
    assert sw.check_item({**Q, "kinds": ["concept"]}, "q1")

def test_unknown_kind_fails():
    assert "unknown" in sw.check_item({**Q, "kinds": [None, "guess", None]}, "q1")[0]

def test_kind_on_answer_fails():
    assert "right answer" in sw.check_item({**Q, "kinds": ["slip", None, None]}, "q1")[0]

def test_type_item_fails():
    assert sw.check_item({"q": "x", "type": "type", "accept": ["a"], "kinds": []}, "q1")

def test_kinds_edge_cases():
    assert sw.check_item({**Q, "kinds": [None, None, None]}, "q1") == []
    assert sw.check_item({**Q, "kinds": [None, "", None]}, "q1") == []
    for bad in ("abc", None, {"a": 1}, [None, 5, None], [None, "Concept", None]):
        assert sw.check_item({**Q, "kinds": bad}, "q1"), bad

def test_defer_dead_after_answer():
    # a skip clicked after the answer used to drop the next queued item and duplicate this one
    g = (Path(__file__).parent.parent / "templates" / "game.html").read_text(encoding="utf-8")
    assert "function defer(it){if(S.answeredNow===it||S.queue[0]!==it.qi)return;" in g
    ans = g[g.index("function answer("):g.index("function levelUp(")]
    assert "getElementById('defer')" in ans

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
