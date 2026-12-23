"""Download CLINC150 and keep only what this project tests on. Prints counts, never messages.

Source: Larson et al. (2019), CC BY 3.0. Paid crowd workers wrote these messages.
"""
import hashlib
import json
import urllib.request

from common import LABELS, REAL, RESULTS, save_json, write_jsonl

URL = "https://raw.githubusercontent.com/clinc/oos-eval/master/data/data_full.json"


def main():
    REAL.mkdir(parents=True, exist_ok=True)
    raw_path = REAL / "data_full.json"
    if not raw_path.exists():
        with urllib.request.urlopen(URL, timeout=120) as r:
            raw_path.write_bytes(r.read())
    raw = raw_path.read_bytes()
    data = json.loads(raw)
    pick = lambda parts: [{"text": t, "intent": y} for p in parts for t, y in data[p] if y in LABELS]
    train, test = pick(["train"]), pick(["val", "test"])
    off = [{"text": t, "intent": "off_topic"} for p in ("oos_val", "oos_test") for t, _ in data[p]]
    write_jsonl(REAL / "train.jsonl", train)
    write_jsonl(REAL / "test.jsonl", test)
    write_jsonl(REAL / "off_topic.jsonl", off)
    counts = {
        "source": URL,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "intents_found": len({r["intent"] for r in train}),
        "train_reference": len(train),
        "real_test": len(test),
        "real_off_topic": len(off),
        "train_per_intent": sorted({sum(r["intent"] == i for r in train) for i in LABELS}),
        "test_per_intent": sorted({sum(r["intent"] == i for r in test) for i in LABELS}),
    }
    save_json(RESULTS / "real_data_counts.json", counts)
    print(json.dumps(counts, indent=2))
    assert (counts["intents_found"], len(train), len(test), len(off)) == (12, 1200, 600, 1100)


if __name__ == "__main__":
    main()
