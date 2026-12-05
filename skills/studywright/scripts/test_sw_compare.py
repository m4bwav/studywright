import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import sw

def run(d):
    sw.WARNS.clear()
    sw.check_compare(d)
    return list(sw.WARNS)

def test_mixed_without_compare_warns():
    w = run({"questions": [{"topic": "Area", "q": "Area of a 3 by 4 rectangle?"}, {"topic": "Perimeter", "q": "Perimeter of a 3 by 4 rectangle?"}]})
    assert len(w) == 1 and "COMPARE-ITEM" in w[0]

def test_compare_wording_quiet():
    assert run({"questions": [{"topic": "Area", "q": "Area?"}, {"topic": "Perimeter", "q": "Fencing a yard: which formula do you need?"}]}) == []

def test_flag_quiet():
    assert run({"questions": [{"topic": "A", "q": "x"}, {"topic": "B", "q": "y", "compare": True}]}) == []

def test_one_topic_quiet():
    assert run({"questions": [{"topic": "A", "q": "x"}, {"topic": "A", "q": "y"}]}) == []

def test_choice_forms_quiet():
    for q in ["Is ice a solid or a liquid?", "Which is faster, sound or light?", "How are plant and animal cells alike?", "Sort each set: tight or scattered?", "Philip Nolan: filibuster or not?"]:
        assert run({"questions": [{"topic": "A", "q": "x"}, {"topic": "B", "q": q}]}) == [], q

def test_plain_word_use_warns():
    for q in ["Who did Texas compare its flag design to?", "Why do offspring differ from parents?", "Which number is prime?", "Evolution is the process by which different kinds arise."]:
        assert run({"questions": [{"topic": "A", "q": "x"}, {"topic": "B", "q": q}]}), q

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
