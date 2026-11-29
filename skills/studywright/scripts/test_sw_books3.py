import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import sw
from sw import check_elaborate, check_warmup


def test_elaborate_absent_is_fine():
    assert check_elaborate({"questions": [{"q": "a"}]}) == []


def test_elaborate_string_is_fine():
    assert check_elaborate({"questions": [{"q": "a", "elaborate": "like the baker you know"}]}) == []


def test_elaborate_empty_fails():
    assert check_elaborate({"questions": [{"q": "a", "elaborate": "  "}]}) == ["q1: 'elaborate' must be a non-empty string"]


def test_elaborate_non_string_fails():
    assert check_elaborate({"questions": [{"q": "a", "elaborate": 3}]}) == ["q1: 'elaborate' must be a non-empty string"]


def run_warmup(r):
    sw.WARNS.clear()
    check_warmup(r)
    return list(sw.WARNS)


def test_warmup_at_four_is_quiet():
    assert run_warmup({"deck": "d", "first_try_misses": [1, 2, 3, 4]}) == []


def test_warmup_over_four_warns():
    w = run_warmup({"deck": "d", "first_try_misses": [1, 2, 3, 4, 5]})
    assert len(w) == 1 and w[0].startswith("WARMUP-OVER-4 d:")


def test_warmup_missing_key_is_quiet():
    assert run_warmup({"deck": "d"}) == []


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
