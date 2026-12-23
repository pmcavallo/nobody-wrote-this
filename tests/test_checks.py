import json
import subprocess
import sys

import numpy as np
import pytest

import check_round
import scan_public
from assemble import hold_out
from common import INVENTED, LABELS, NOT_PUBLISHED, ROOT, boot_range, compare, flat, overlap_matrix
from run_experiments import choose_threshold, flipped_labels, handover_scores


def row(i, text, intent="carry_on", difficulty="easy"):
    return {"id": f"x-{intent}-{i:03d}", "text": text, "intent": intent, "difficulty": difficulty, "round": 1}


GOOD = [row(1, "how big can my cabin bag be"), row(2, "Is a guitar ok up there with me?"), row(3, "liquids??"),
        row(4, "They made me check it last time. What fits under the seat?")]


def problems(rows, **kw):
    return " / ".join(check_round.check(rows, kw.get("n", len(rows)), kw.get("mix"), ["carry_on"], kw.get("earlier", ()))[0])


def test_varied_messages_pass():
    # four messages, so one skeleton can never be under 2%; a single use is always allowed
    assert problems(GOOD) == ""


def test_exact_duplicate_is_caught_despite_capitals_and_marks():
    assert "exact duplicates" in problems(GOOD + [row(5, "LIQUIDS")])


def test_duplicate_of_an_earlier_round_is_caught():
    assert "exact duplicates" in problems([row(9, "Liquids!")], earlier=GOOD)


def test_near_copy_is_caught_with_numbers_ignored():
    a = row(5, "can i bring 2 bags of rice on the plane with me")
    b = row(6, "Can I bring 3 bags of rice on the plane with me")
    assert "near copies" in problems([a, b])


def test_template_smell_is_caught():
    rows = [row(i, f"I want to fly to {c} on {d}") for i, (c, d) in enumerate([("Lima", "Monday"), ("Oslo", "Friday"), ("Rome", "June 3")])]
    assert "skeleton" in problems(rows)
    assert check_round.skeleton("I want to fly to Lima on Monday") == check_round.skeleton("i want to fly to oslo on june 3")


@pytest.mark.parametrize("text", ["mail me at jane" + chr(64) + "example.com", "call 555 010 1234", "booking 1234567", "is hilton ok with this"])
def test_banned_text_is_flagged(text):
    assert "flagged" in problems([row(1, text)])


def test_difficulty_mix_is_checked():
    assert "difficulty" in problems(GOOD, mix={"easy": 0.6, "hard": 0.3, "edge": 0.1})


def test_overlap():
    m = overlap_matrix(["a b c d"], ["a b c d", "a b c x", "z"])
    assert m[0].tolist() == pytest.approx([1.0, 0.6, 0.0])
    assert flat("What's  UP, 2 day?") == "whats up 2 day"


def test_hold_out_is_balanced_repeatable_and_separate():
    rows = [row(i, f"m{i}", intent) for intent in LABELS for i in range(50)]
    kept, held = hold_out(rows)
    assert len(held) == 60 and len(kept) == 540
    assert all(sum(r["intent"] == l for r in held) == 5 for l in LABELS)
    assert not {r["id"] for r in kept} & {r["id"] for r in held}
    assert [r["id"] for r in hold_out(rows)[1]] == [r["id"] for r in held]


def test_flips_are_repeatable_and_always_wrong():
    rows = [row(i, f"m{i}", intent) for intent in LABELS for i in range(50)]
    key = flipped_labels(rows, 0)
    truth = {r["id"]: r["intent"] for r in rows}
    assert len(key) == 24 and key == flipped_labels(rows, 0)
    assert all(truth[i] != wrong for i, wrong in key.items())


def test_threshold_counts_off_topic_as_wrong():
    conf, right = np.array([0.9, 0.9, 0.6, 0.5]), np.array([1, 1, 1, 0], dtype=bool)
    off = np.array([0.8, 0.3, 0.3, 0.3])
    t, reached = choose_threshold(conf, right, off)
    assert reached and t == pytest.approx(0.81)
    s = handover_scores(conf, right, off, 0.55)
    assert s["answers_alone"] == 0.75 and s["answers_that_are_right_counting_off_topic"] == pytest.approx(0.75)


def test_threshold_says_when_the_target_is_out_of_reach():
    t, reached = choose_threshold(np.array([0.9, 0.8]), np.array([False, True]), np.array([0.95, 0.95]))
    assert not reached


def test_ranges():
    a = np.r_[np.ones(90), np.zeros(10)]
    lo, hi = boot_range(a)
    assert lo < 0.9 < hi
    assert compare(a, a)["verdict"] == "no clear difference"
    assert compare(a, np.zeros(100))["verdict"] == "first is higher"


def test_a_gap_smaller_than_seed_luck_is_not_clear():
    a = np.zeros((2, 100))
    a[0, :40], a[1, :10] = 1, 1  # seeds score 40% and 10%, mean 25%
    b = np.zeros((2, 100))
    b[:, :5] = 1
    out = compare(a, b)
    assert out["range_95"][0] > 0 and out["verdict"] == "no clear difference"


def test_threshold_and_settings_use_different_messages(monkeypatch):
    import assemble
    rows = [row(i, f"m{i}", intent) for intent in LABELS for i in range(50)]
    monkeypatch.setattr(assemble, "load_rounds", lambda rounds, keep_excluded=False: rows)
    monkeypatch.setattr(assemble, "last_round", lambda: 4)
    tune, (kept, cal) = assemble.tuning_split()[1], assemble.threshold_split()
    ids = lambda rs: {r["id"] for r in rs}
    assert len(tune) == len(cal) == 60 and not ids(tune) & ids(cal) and not ids(kept) & ids(cal)
    # leaving a few messages out later must not move anything between the parts
    gone = {rows[i]["id"] for i in (3, 77, 200, 311)}
    monkeypatch.setattr(assemble, "load_rounds", lambda rounds, keep_excluded=False: rows if keep_excluded else [r for r in rows if r["id"] not in gone])
    assert ids(assemble.tuning_split()[1]) == ids(tune) - gone
    assert ids(assemble.threshold_split()[1]) == ids(cal) - gone


def test_scan_blocks_private_patterns():
    dash = chr(0x2014)
    text = f"write to jane.sample{'@'}example.com {dash} see {'C:'}\\Users\\jane"
    assert {why for _, why in scan_public.scan_text(text, None)} == {"email address", "em dash", "Windows path"}
    assert scan_public.scan_text("a normal line about flight 212", None) == []


@pytest.mark.skipif(not (ROOT / "CLAUDE.md").exists(), reason="the local rules file is not published")
def test_scan_blocks_every_private_word():
    rules = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    listed = rules.split("Never commit any of these words: ")[1].split(".")[0].split(",")
    rx = scan_public.private_words()
    assert len(listed) == 5 and all(rx.search(w.strip().lower()) for w in listed)


HAVE_MESSAGES = any(INVENTED.rglob("*.jsonl"))


@pytest.mark.skipif(not HAVE_MESSAGES, reason=NOT_PUBLISHED)
def test_every_invented_file_is_valid():
    for p in (ROOT / "data" / "invented").rglob("*.jsonl"):
        for line in p.read_text(encoding="utf-8").splitlines():
            assert json.loads(line)["text"].strip()


@pytest.mark.skipif(HAVE_MESSAGES, reason="only for the version without the messages")
@pytest.mark.parametrize("step", ["leak_check.py", "assemble.py", "check_round.py round_01", "rewrite.py none.json", "make_demo.py",
                                  "make_notebook.py", "large_model.py score", "run_experiments.py exp1"])
def test_steps_that_need_the_messages_stop_with_a_clear_sentence(step):
    out = subprocess.run([sys.executable, *(f"scripts/{step}".split())], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode != 0 and out.stderr.strip() == NOT_PUBLISHED
