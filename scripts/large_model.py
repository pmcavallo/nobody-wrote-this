"""Experiment 8: a large model labels the 600 real messages without any training.

python scripts/large_model.py split     write the messages without labels, shuffled, in six parts (never committed)
python scripts/large_model.py score     compare the labels it gave with the right ones
Run only after every message is written and every other result is saved.
The score compares with the other models, so it needs the messages, which are not published.
"""
import json
import random
import sys

import numpy as np

import run_experiments as rx
from common import LABELS, REAL, RESULTS, SEALED, boot_range, compare, load_json, load_real, need_messages, read_jsonl, save_json, write_jsonl

PARTS = 6


def split():
    order = list(range(600))
    random.Random(8).shuffle(order)
    # random ids: the row number would give away the label, because the source file is sorted by intent
    ids = random.Random(9).sample(range(1000, 10000), 600)
    save_json(SEALED / "large_model_ids.json", {str(ids[i]): i for i in range(600)})
    rows = load_real("test")
    for p in range(PARTS):
        write_jsonl(REAL / "large_model_2" / f"part_{p + 1}.jsonl", [{"n": ids[i], "text": rows[i]["text"]} for i in order[p::PARTS]])
    print("parts written:", PARTS)


def score():
    need_messages()
    rows = load_real("test")
    row = load_json(SEALED / "large_model_ids.json")
    given = {row[str(r["n"])]: r["label"] for p in range(PARTS) for r in read_jsonl(REAL / "large_model_2" / f"labels_{p + 1}.jsonl")}
    assert sorted(given) == list(range(600)), "every message needs exactly one label"
    assert set(given.values()) <= set(LABELS), set(given.values()) - set(LABELS)
    right = np.array([given[i] == r["intent"] for i, r in enumerate(rows)], dtype=float)
    write_jsonl(SEALED / "large_model_labels.jsonl", [{"n": i, "label": given[i]} for i in range(600)])
    other = {k: rx.correct(*k)[0] for k in (("fine", "plain_all"), ("fine", "real1200"), ("small", "plain_all"))}
    out = {**rx.stamp(), "right": float(right.mean()), "range_95": boot_range(right), "messages": 600,
           "note": "The dataset is public since 2019, so the large model may have seen it.",
           "against": {" on ".join(k): compare(right, v) for k, v in other.items()}}
    save_json(RESULTS / "exp8_large_model.json", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"split": split, "score": score}[sys.argv[1]]()
