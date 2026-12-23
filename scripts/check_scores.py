"""Check the main table of the README from the saved predictions. No training, and no invented message is needed.

python scripts/check_scores.py     needs only numpy and scikit-learn

It downloads the public CLINC150 test messages (Larson et al., 2019, CC BY 3.0) for their labels, reads what each
trained model answered (data/sealed/preds), and counts the right answers again. It never prints a message.
"""
import contextlib
import io
import sys

import numpy as np

import get_real_data
from common import LABEL_ID, REAL, RESULTS, SEALED, boot_range, load_json, load_real

TABLE = [  # what it learned from, then the saved runs of each model and where its score was first reported
    ("All invented messages", {"small": "plain_all", "fine": "plain_all_90"}),
    ("1,200 invented messages", {"small": "plain1200", "fine": "plain1200"}),
    ("1,200 real messages", {"small": "real1200", "fine": "real1200"}),
]
RUNS = {"small": 5, "fine": 3}


def reported():
    """The scores in the results files, by model and training set."""
    one, two = load_json(RESULTS / "exp1_invented_vs_real.json"), load_json(RESULTS / "exp2_knows_english.json")
    rows = two["scores"] + [one["same_size"]["invented_1200"], two["same_size"]["invented_1200"]]
    return {(r["model"], r["trained_on"]): r["mean"] for r in rows}


def score(model, name, answers):
    runs = [np.load(SEALED / "preds" / f"{model}__{name}__s{s}.npz") for s in range(RUNS[model])]
    right = np.array([z["real_test"].argmax(1) == answers for z in runs], dtype=float)
    return right.mean(), boot_range(right.mean(0)), int(runs[0]["n_train"])


def main():
    expected = load_json(RESULTS / "real_data_counts.json")["sha256"]
    if not all((REAL / f"{part}.jsonl").exists() for part in ("train", "test", "off_topic")):
        print("Downloading CLINC150 ...")
        with contextlib.redirect_stdout(io.StringIO()):
            get_real_data.main()
        if load_json(RESULTS / "real_data_counts.json")["sha256"] != expected:
            sys.exit("CLINC150 has changed since this project used it, so the scores cannot be compared.")
    answers = np.array([LABEL_ID[r["intent"]] for r in load_real("test")])
    before, same = reported(), True
    print(f"\nRight answers on {len(answers)} real messages (average of {RUNS['small']} and {RUNS['fine']} training runs, 95% range)\n")
    print(f"{'Trained on':<25}{'Small network':<34}Model that already knew English (fine-tuned)")
    for title, runs in TABLE:
        cells = []
        for model, name in runs.items():
            mean, (low, high), n = score(model, name, answers)
            same &= abs(mean - before[model, name if (model, name) in before else "plain_all"]) < 1e-9
            cells.append(f"{mean:.1%} ({low:.1%} to {high:.1%}), n={n:,}")
        print(f"{title:<25}{cells[0]:<34}{cells[1]}")
    print("\nThe same as in results/." if same else "\nNOT the same as in results/.")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
