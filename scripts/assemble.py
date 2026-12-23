"""Build every training set by name, so each experiment uses exactly the same rows.

real1200          the real reference messages
plain120          10 per intent from round 1 (a different draw for each seed)
plain720          round 1
plain1200         100 per intent from rounds 1 to 4 (a different draw for each seed), the size of the real reference
plain2880         rounds 1 to 4 (the base)
plain_all         every finished plain round
plain_all_90      the same without the 10% held out for choosing the handover threshold
                  (the messages that chose the settings are never used for the threshold)
templates2880     sentences filled in by a script (Experiment 4 only)
base_repair       rounds 1 to 4 plus the 1,440 repair messages
base_plain        rounds 1 to 4 plus rounds 5 and 6
all_plus_repair   every plain round plus the repair messages

Every set except real1200 needs the messages, which are not published. The file stays here as a record of the method.
"""
import os
import random
from collections import Counter, defaultdict

from common import INVENTED, LABELS, TEMPLATES, excluded_ids, load_real, load_rounds, load_set, need_messages, read_jsonl

HOLD_OUT_SEED = 7
TUNE_SEED = 11


def last_round():
    """The last complete plain round that has passed its checks (a quality file that says PASS)."""
    from common import QUALITY
    n = 0
    while True:
        report = QUALITY / f"round_{n + 1:02d}.md"
        if not report.exists() or "**PASS**" not in report.read_text(encoding="utf-8"):
            return min(n, int(os.environ.get("ROUNDS", n)))  # ROUNDS=4 rebuilds the project as it was after round 4
        n += 1


def hold_out(rows, share=0.1, seed=HOLD_OUT_SEED):
    """Split off a share of each intent. Returns (kept, held)."""
    rng = random.Random(seed)
    by = defaultdict(list)
    for r in rows:
        by[r["intent"]].append(r["id"])
    held = {i for intent in LABELS for i in rng.sample(sorted(by[intent]), round(share * len(by[intent])))}
    return [r for r in rows if r["id"] not in held], [r for r in rows if r["id"] in held]


def tuning_split():
    """Rounds 1 to 4: 90% to train and 10% to choose the settings. Drawn before any message is left out, so it never moves."""
    held = {r["id"] for r in hold_out(load_rounds(range(1, 5), keep_excluded=True), seed=TUNE_SEED)[1]}
    rows = load_rounds(range(1, 5))
    return [r for r in rows if r["id"] not in held], [r for r in rows if r["id"] in held]


def threshold_split():
    """All plain rounds: 90% to train and 10% to choose the threshold. No message that chose the settings is in the 10%."""
    rows = load_rounds(range(1, last_round() + 1))
    everything = load_rounds(range(1, last_round() + 1), keep_excluded=True)
    used = {r["id"] for r in hold_out(load_rounds(range(1, 5), keep_excluded=True), seed=TUNE_SEED)[1]}
    share = 0.1 * len(everything) / (len(everything) - len(used))
    held = {r["id"] for r in hold_out([r for r in everything if r["id"] not in used], share)[1]}
    return [r for r in rows if r["id"] not in held], [r for r in rows if r["id"] in held]


def calibration():
    """Equal numbers of held-out travel messages and invented off-topic messages."""
    _, travel = threshold_split()
    off = load_set("off_topic")
    rng = random.Random(HOLD_OUT_SEED)
    n = min(len(travel), len(off))
    return rng.sample(travel, n), rng.sample(off, n)


def training_set(name, seed=0):
    if name == "real1200":
        return load_real("train")
    if name == "plain120":
        rng = random.Random(100 + seed)
        rows = load_rounds([1])
        return [r for intent in LABELS for r in rng.sample([x for x in rows if x["intent"] == intent], 10)]
    if name == "plain1200":
        rng = random.Random(200 + seed)
        rows = load_rounds(range(1, 5))
        return [r for intent in LABELS for r in rng.sample([x for x in rows if x["intent"] == intent], 100)]
    if name == "plain720":
        return load_rounds([1])
    if name == "plain2880":
        return load_rounds(range(1, 5))
    if name == "plain_all":
        return load_rounds(range(1, last_round() + 1))
    if name == "plain_all_90":
        return threshold_split()[0]
    if name == "templates2880":
        out = excluded_ids()
        return [r for p in sorted(TEMPLATES.glob("*.jsonl")) for r in read_jsonl(p) if r["id"] not in out]
    if name == "base_repair":
        return load_rounds(range(1, 5)) + load_set("repair")
    if name == "base_plain":
        return load_rounds(range(1, 7))
    if name == "all_plus_repair":
        return training_set("plain_all") + load_set("repair")
    raise ValueError(name)


if __name__ == "__main__":
    need_messages()
    print("last complete plain round:", last_round())
    for folder in sorted(p for p in INVENTED.iterdir() if p.is_dir()):
        rows, usable = load_set(folder.name, keep_excluded=True), load_set(folder.name)
        print(f"{folder.name}: {len(rows)} written, {len(usable)} usable, {len(Counter(r['intent'] for r in rows))} labels")
