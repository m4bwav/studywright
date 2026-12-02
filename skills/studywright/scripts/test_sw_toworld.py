import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import sw


def deck(topics):
    qs = [{"topic": t, "q": f"{t} {i}?", "choices": ["a", "b"], "answer": 0, "explain": f"{t} why {i}"}
          for t, n in topics for i in range(n)]
    return {"id": "d", "title": "T", "subject": "Science: x", "intro": "i", "questions": qs}


def test_last_topic_becomes_walled_tower_sixth_or_later():
    w = sw.to_world(deck([("A", 4), ("B", 4), ("C", 4), ("D", 4), ("E", 4), ("Tower", 5)]), hall_name="Tower of Origins")
    regs = w["regions"]
    assert w["mode"] == "world" and len(regs) == 6
    hall = regs[-1]
    assert hall["hall"] and hall["walls"] and hall["biome"] == "hall" and hall["locked"] == 4
    assert hall["id"] == "tower-of-origins" and hall["boss"] == "guardian"
    assert [q["r"] for q in w["questions"]].count(hall["id"]) == 5
    assert len(w["questions"]) == 25 and all(r["teach"] for r in regs)


def test_few_topics_split_to_five_open_regions():
    w = sw.to_world(deck([("A", 10), ("B", 2), ("Hall", 3)]))
    open_regs = [r for r in w["regions"] if not r.get("hall")]
    assert len(open_regs) == 5
    ids = {r["id"] for r in w["regions"]}
    assert len(ids) == 6 and all(q["r"] in ids for q in w["questions"])


def test_big_topic_splits_at_twenty_and_hall_topic_option():
    w = sw.to_world(deck([("Big", 45), ("B", 1), ("C", 1), ("D", 1), ("Hall", 2)]), hall_topic="B")
    counts = {}
    for q in w["questions"]:
        counts[q["r"]] = counts.get(q["r"], 0) + 1
    assert max(counts.values()) <= 20 and w["regions"][-1]["name"] == "Tower of B"


def test_why_hook_elaborate_fold_into_world_keys():
    d = deck([("A", 5), ("B", 1), ("C", 1), ("D", 1), ("E", 1), ("H", 1)])
    d["questions"][0].update(why={"q": "Why?", "choices": ["r", "m"], "answer": 0, "explain": "e"},
                             hook="1831 + 5 = 1836", elaborate="links")
    q = sw.to_world(d)["questions"][0]
    assert "why" not in q and "hook" not in q and "elaborate" not in q
    assert q["variants"][-1]["q"] == "Why?" and "1831 + 5 = 1836" in q["explain"] and "links" in q["explain"]


def test_bad_hall_topic_raises():
    try:
        sw.to_world(deck([("A", 3), ("B", 3)]), hall_topic="Nope")
    except ValueError as e:
        assert "Nope" in str(e)
    else:
        raise AssertionError("expected ValueError")
