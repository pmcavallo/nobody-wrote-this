"""Shared names, paths and small helpers. Every other script imports this file."""
import json
import re
import sys
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
INVENTED = ROOT / "data" / "invented"
TEMPLATES = ROOT / "data" / "templates"
SEALED = ROOT / "data" / "sealed"
REAL = ROOT / "data" / "real"
CARDS = ROOT / "data" / "cards"
RESULTS = ROOT / "results"
QUALITY = ROOT / "docs" / "quality"

INTENTS = {
    "book_flight": "buy or find a flight",
    "flight_status": "know if a flight is on time, boarding or landing",
    "lost_luggage": "report or find a missing bag",
    "carry_on": "know the rules for bags in the cabin",
    "car_rental": "rent a car",
    "book_hotel": "find or book a place to stay",
    "travel_suggestion": "get ideas for what to do or see somewhere",
    "travel_alert": "know about safety warnings for a place",
    "restaurant_reservation": "book a table",
    "cancel_reservation": "cancel a table they booked",
    "confirm_reservation": "check that a table is booked",
    "restaurant_reviews": "know if a restaurant or its food is any good",
}
LABELS = list(INTENTS)
LABEL_ID = {name: i for i, name in enumerate(LABELS)}
NEAR_COPY = 0.8
NOT_PUBLISHED = "This step needs the messages, which are not published."


def need_messages():
    """Stop with one clear sentence when the invented messages are not here. The scripts stay as a record of the method."""
    if not any(INVENTED.rglob("*.jsonl")):
        raise SystemExit(NOT_PUBLISHED)


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def save_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def excluded_ids():
    """Ids removed from training because they match a real message or a sealed attack message.

    Stops if leak_check.py has never run, so the filter cannot fail silently.
    """
    need_messages()
    path = ROOT / "data" / "excluded_ids.json"
    if not path.exists():
        raise SystemExit("Run scripts/leak_check.py first: data/excluded_ids.json is missing.")
    return set(load_json(path)["ids"])


def folder(name):
    """The second attack set lives with the sealed files, away from everything a writer can open."""
    return SEALED / name if name == "attack_b" else INVENTED / name


def load_set(name, keep_excluded=False):
    """Load one folder of invented messages, for example 'round_01' or 'off_topic'."""
    need_messages()
    rows = []
    for path in sorted(folder(name).glob("*.jsonl")):
        rows += read_jsonl(path)
    if not keep_excluded:
        out = excluded_ids()
        rows = [r for r in rows if r["id"] not in out]
    return rows


def load_rounds(rounds, keep_excluded=False):
    rows = []
    for n in rounds:
        rows += load_set(f"round_{n:02d}", keep_excluded)
    return rows


def load_real(part):
    """part is 'train' (1,200), 'test' (600) or 'off_topic' (1,100). Never print these."""
    return read_jsonl(REAL / f"{part}.jsonl")


# ---------- comparing messages ----------

def words(text):
    """Lower-case words, numbers dropped."""
    text = text.lower().replace("\u2019", "'")
    return [w for w in re.findall(r"[^\W_]+(?:'[^\W_]+)?", text) if not any(c.isdigit() for c in w)]


def flat(text):
    """Text with capitals, punctuation and spacing removed, numbers kept."""
    return " ".join(re.findall(r"[^\W_]+", text.lower().replace("\u2019", "'").replace("'", "")))


def overlap_matrix(a, b):
    """Word overlap (shared words / all words) for every pair of messages."""
    vec = CountVectorizer(analyzer=lambda t: sorted(set(words(t))) or ["<none>"], binary=True, dtype=np.int32)
    vec.fit(list(a) + list(b))
    xa, xb = vec.transform(a), vec.transform(b)
    shared = (xa @ xb.T).toarray().astype(np.float32)
    na = np.asarray(xa.sum(1)).ravel()[:, None]
    nb = np.asarray(xb.sum(1)).ravel()[None, :]
    return shared / (na + nb - shared)


# ---------- ranges ----------

def boot_range(per_message, n=10000, seed=0):
    """95% range for the mean of per-message scores, by resampling the test messages."""
    x = np.asarray(per_message, dtype=float)
    rng = np.random.default_rng(seed)
    means = np.array([x[rng.integers(0, len(x), len(x))].mean() for _ in range(n)])
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def compare(a, b, n=10000, seed=0):
    """a minus b on the same test messages (paired bootstrap). One row per seed, one column per message.

    A difference is called clear only if its range leaves out zero AND it is larger than the
    gap between the best and worst seed of either model.
    """
    a, b = np.atleast_2d(np.asarray(a, dtype=float)), np.atleast_2d(np.asarray(b, dtype=float))
    d = a.mean(0) - b.mean(0)
    lo, hi = boot_range(d, n, seed)
    spread = float(max(np.ptp(a.mean(1)), np.ptp(b.mean(1))))
    clear = not lo <= 0 <= hi and abs(d.mean()) > spread
    verdict = "no clear difference" if not clear else ("first is higher" if d.mean() > 0 else "first is lower")
    return {"difference": float(d.mean()), "range_95": [lo, hi], "largest_seed_spread": spread, "verdict": verdict}
