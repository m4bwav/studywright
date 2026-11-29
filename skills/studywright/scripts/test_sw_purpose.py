import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import sw

def run(d):
    sw.WARNS.clear()
    sw.check_purpose(d)
    return list(sw.WARNS)

def test_vague_practice_warns():
    w = run({"intro": "You need this for Friday's quiz.", "practice": "practice math"})
    assert len(w) == 1 and w[0].startswith("VAGUE-PRACTICE")

def test_specific_practice_quiet():
    assert run({"intro": "Fractions matter on Friday's quiz.", "practice": "convert fractions to decimals, two digits, typed"}) == []

def test_no_why_line_warns():
    w = run({"intro": "Solids, liquids and gases.", "practice": "name the state change from a picture"})
    assert len(w) == 1 and w[0].startswith("NO-WHY-LINE")

def test_why_in_intro_quiet():
    assert run({"intro": "Cells matter because every living thing is built from them."}) == []

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
