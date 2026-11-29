import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import sw


def run(d):
    sw.WARNS.clear()
    sw.check_explain_praise(d)
    return list(sw.WARNS)


def test_praise_in_explain_warns():
    w = run({"questions": [{"explain": "Great job! Ice melts because heat speeds the molecules."}]})
    assert len(w) == 1 and "FEEDBACK-MIXED-PRAISE" in w[0]


def test_plain_reason_quiet():
    assert run({"questions": [{"explain": "Heat speeds the molecules, so the solid melts.", "win": "Well done!"}]}) == []


def test_missing_explain_quiet():
    assert run({"questions": [{}, {"explain": 3}]}) == []


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
