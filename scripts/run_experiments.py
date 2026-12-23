"""Run the experiments. Every number in the README, notebook and reports comes from here.

python scripts/run_experiments.py tune            choose settings on invented messages only
python scripts/run_experiments.py exp1 exp2 ...   run some experiments
python scripts/run_experiments.py stage2          1, 2, 3, 4, 5 and 7
python scripts/run_experiments.py stage3          6
python scripts/run_experiments.py details         by intent and confusion (only after all writing is finished)

Predictions are kept in data/sealed/preds, so a model is trained once and reused.
Until all writing is finished this prints overall scores only.
It needs the messages, which are not published. It stays here as a record of the method.
To check the main scores from the saved predictions, use scripts/check_scores.py.
"""
import hashlib
import json
import random
import sys
import time

import numpy as np

import train
import leak_check
from assemble import calibration, last_round, training_set, tuning_split
from common import (LABEL_ID, LABELS, NEAR_COPY, RESULTS, SEALED, boot_range, compare, load_json, load_real,
                    load_set, overlap_matrix, save_json)

SEEDS = {"small": [0, 1, 2, 3, 4], "fine": [0, 1, 2]}
PREDS = SEALED / "preds"
OPENED = SEALED / "WRITING-FINISHED.txt"
TARGET = 0.95
GRID = np.round(np.arange(0, 1.0, 0.01), 2)
SETTINGS = RESULTS / "settings.json"
if SETTINGS.exists():
    train.SMALL.update(load_json(SETTINGS)["small"])
    train.FINE.update(load_json(SETTINGS)["fine"])


def texts(rows):
    return [r["text"] for r in rows]


def canonical(name, model="small"):
    n = last_round()
    if model == "fine" and name == "plain_all" and n > 6:
        return "plain_all_90"  # one set of long runs serves the main comparison and the handover (docs/DECISIONS.md)
    return {("plain_all", 4): "plain2880", ("base_plain", 6): "plain_all"}.get((name, n), name)


def fingerprint(model, rows, seed, evals):
    cfg = train.SMALL if model == "small" else train.FINE
    body = json.dumps([cfg, seed, [(r["text"], r["intent"]) for r in rows]] + [(k, texts(v)) for k, v in sorted(evals.items())])
    return hashlib.sha256(body.encode()).hexdigest()


_EVALS = {}


def eval_sets():
    if not _EVALS:
        _EVALS.update({"real_test": load_real("test"), "real_off": load_real("off_topic")})
        travel, off = calibration()
        _EVALS.update({"cal_travel": travel, "cal_off": off})
        for name in ("attack_a", "attack_b"):
            rows = load_set(name)
            if rows:
                _EVALS[name] = rows
    return _EVALS


def get_run(model, name, seed):
    """Train one model (or reuse it) and return its probabilities on every test set."""
    name = canonical(name, model)
    rows = training_set(name, seed)
    sets = eval_sets()
    sets = {k: v for k, v in sets.items() if v}
    attacked = ("plain2880", "base_repair", "base_plain", "all_plus_repair", "plain_all", "real1200") if model == "small" else ("base_repair", "base_plain", "real1200")
    if name not in attacked:  # the fine-tuned base network is not tested on attacks, to save hours of retraining
        sets = {k: v for k, v in sets.items() if not k.startswith("attack")}
    if name not in ("plain_all_90", "real1200"):
        sets = {k: v for k, v in sets.items() if not k.startswith("cal")}
    key = fingerprint(model, rows, seed, sets)
    path = PREDS / f"{model}__{name}__s{seed}.npz"
    if path.exists():
        z = np.load(path)
        if str(z["key"]) == key:
            return {k: z[k] for k in sets} | {"n_train": int(z["n_train"])}
    t = time.time()
    m = train.MODELS[model](seed).fit(texts(rows), [r["intent"] for r in rows])
    out = {k: m.proba(texts(v)).astype(np.float32) for k, v in sets.items()}
    PREDS.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, key=key, n_train=len(rows), seconds=time.time() - t, **out)
    print(f"  trained {model} on {name} ({len(rows)} messages, seed {seed}) in {time.time() - t:.0f} s", flush=True)
    return out | {"n_train": len(rows)}


def truth(rows):
    return np.array([LABEL_ID.get(r["intent"], -1) for r in rows])


def correct(model, name, on="real_test"):
    """One row per seed, one column per test message, 1 if right."""
    y = truth(eval_sets()[on])
    runs = [get_run(model, name, s) for s in SEEDS[model]]
    return np.array([r[on].argmax(1) == y for r in runs]).astype(float), runs[0]["n_train"]


def summary(model, name, on="real_test"):
    c, n = correct(model, name, on)
    by_seed = c.mean(1)
    return {"model": model, "trained_on": name, "n_train": n, "tested_on": on, "n_test": c.shape[1], "seeds": len(c),
            "mean": float(by_seed.mean()), "by_seed": [float(x) for x in by_seed],
            "lowest_seed": float(by_seed.min()), "highest_seed": float(by_seed.max()), "range_95": boot_range(c.mean(0))}


def pair(a, b, on="real_test"):
    ca, cb = correct(*a, on)[0], correct(*b, on)[0]
    out = compare(ca, cb)
    out.update({"first": " on ".join(a), "second": " on ".join(b), "tested_on": on,
                "every_seed_of_the_higher_beats_every_seed_of_the_lower":
                    bool(ca.mean(1).min() > cb.mean(1).max() or cb.mean(1).min() > ca.mean(1).max())})
    return out


def reading(score):
    return "strong" if score >= 0.85 else "useful" if score >= 0.75 else "weak"


def show(title, rows):
    print(title)
    for r in rows:
        if "mean" in r:
            print(f"  {r['model']:5} on {r['trained_on']:15} n={r['n_train']:<6} {r['tested_on']}: {r['mean']:.1%}  "
                  f"95% range {r['range_95'][0]:.1%} to {r['range_95'][1]:.1%}  seeds {r['lowest_seed']:.1%} to {r['highest_seed']:.1%}")
        else:
            print(f"  {r['first']} minus {r['second']}: {r['difference']:+.1%} ({r['range_95'][0]:+.1%} to {r['range_95'][1]:+.1%}) {r['verdict']}")


def stamp():
    return {"plain_rounds": last_round(), "run_at": time.strftime("%Y-%m-%d %H:%M")}


def tune():
    """Settings are chosen on invented messages only: train on 90%, score on the held-out 10%."""
    if SETTINGS.exists():
        sys.exit("The settings are frozen. results/settings.json already exists.")
    kept, held = tuning_split()
    y = truth(held)
    trials = {"small": [], "fine": []}
    for lr in (0.001, 0.003):
        for epochs in (30, 60, 120):
            for dropout in (0.0, 0.3, 0.5):
                acc, loss = [], []
                for seed in (0, 1, 2):
                    p = train.SmallNet(seed, lr=lr, epochs=epochs, dropout=dropout).fit(texts(kept), [r["intent"] for r in kept]).proba(texts(held))
                    acc.append((p.argmax(1) == y).mean())
                    loss.append(-np.log(p[np.arange(len(y)), y] + 1e-9).mean())
                trials["small"].append({"lr": lr, "epochs": epochs, "dropout": dropout, "passes_run": train.n_epochs(len(kept), {**train.SMALL, "epochs": epochs}), "accuracy": float(np.mean(acc)), "loss": float(np.mean(loss))})
    for lr in (3e-5, 5e-5):
        for epochs in (3, 5):
            p = train.FineTuned(0, lr=lr, epochs=epochs).fit(texts(kept), [r["intent"] for r in kept]).proba(texts(held))
            trials["fine"].append({"lr": lr, "epochs": epochs, "passes_run": train.n_epochs(len(kept), {**train.FINE, "epochs": epochs}), "accuracy": float((p.argmax(1) == y).mean()),
                                   "loss": float(-np.log(p[np.arange(len(y)), y] + 1e-9).mean())})
            print("  ", trials["fine"][-1], flush=True)
    best = {k: max(v, key=lambda t: (round(t["accuracy"], 3), -t["loss"])) for k, v in trials.items()}
    save_json(RESULTS / "tuning.json", {**stamp(), "trained_on": len(kept), "scored_on_held_out_invented": len(held), "trials": trials})
    save_json(SETTINGS, {m: {k: v for k, v in b.items() if k not in ("accuracy", "loss", "passes_run")} for m, b in best.items()})
    print(json.dumps(best, indent=1))


def without_copies(models_and_sets):
    """The same scores without test messages that nearly copy a real training message."""
    test = load_real("test")
    copy = overlap_matrix(texts(test), texts(load_real("train"))).max(1) >= NEAR_COPY
    return {"test_messages_that_copy_real_training": int(copy.sum()),
            "scores_without_them": {f"{m} on {t}": float(correct(m, t)[0][:, ~copy].mean()) for m, t in models_and_sets}}


def exp1():
    a, b = summary("small", "plain_all"), summary("small", "real1200")
    d = pair(("small", "plain_all"), ("small", "real1200"))
    same = summary("small", "plain1200")
    d_same = pair(("small", "plain1200"), ("small", "real1200"))
    save_json(RESULTS / "exp1_invented_vs_real.json", {**stamp(), "guessing": 1 / 12, "invented": a, "real_reference": b,
                                                       "difference": d, "reading": reading(a["mean"]),
                                                       "same_size": {"invented_1200": same, "difference": d_same},
                                                       **without_copies([("small", "plain_all"), ("small", "real1200")])})
    show("Experiment 1", [a, b, d, same, d_same])


def exp1_one_letter():
    """Not planned, added on Dec 23 when real scores were known: the same comparison when the network ignores one-letter words."""
    y, sets = truth(eval_sets()["real_test"]), {"invented": "plain_all", "real": "real1200"}
    right, scores = {}, {}
    for side, name in sets.items():
        rows = [training_set(name, s) for s in SEEDS["small"]]
        right[side, "current"] = correct("small", name)[0]
        right[side, "two_or_more"] = np.array([train.SmallNet(s, words=r"(?u)\b\w\w+\b").fit(texts(r), [x["intent"] for x in r])
                                               .proba(texts(eval_sets()["real_test"])).argmax(1) == y for s, r in zip(SEEDS["small"], rows)], dtype=float)
        for words in ("current", "two_or_more"):
            c = right[side, words]
            scores[f"{side}, {words}"] = {"n_train": len(rows[0]), "mean": float(c.mean()), "by_seed": c.mean(1).tolist(), "range_95": boot_range(c.mean(0))}
    drop = {side: right[side, "two_or_more"].mean(0) - right[side, "current"].mean(0) for side in sets}
    extra_drop = drop["invented"] - drop["real"]
    out = {**stamp(), "note": "Not planned. Added on Dec 23, after the real scores were known. The model and its settings did not change. "
                              "One-letter words include pieces such as the t in don't.",
           "tested_on": "real_test", "n_test": len(y), "scores": scores,
           "invented_minus_real": {w: compare(right["invented", w], right["real", w]) for w in ("current", "two_or_more")},
           "two_or_more_minus_current": {side: compare(right[side, "two_or_more"], right[side, "current"]) for side in sets},
           "extra_drop_of_the_invented_side": {"difference": float(extra_drop.mean()), "range_95": boot_range(extra_drop)}}
    save_json(RESULTS / "exp1b_one_letter_words.json", out)
    print(json.dumps(out, indent=1))


def exp2():
    rows = [summary(m, t) for m in ("small", "fine") for t in ("plain_all", "real1200")]
    same = summary("fine", "plain1200")  # added after Review B: the fine-tuned model at equal size
    d_same = pair(("fine", "plain1200"), ("fine", "real1200"))
    d = [pair(("fine", "plain_all"), ("small", "plain_all")), pair(("fine", "real1200"), ("small", "real1200")),
         pair(("fine", "plain_all"), ("fine", "real1200")), pair(("fine", "plain_all"), ("small", "real1200"))]
    save_json(RESULTS / "exp2_knows_english.json", {**stamp(), "scores": rows, "differences": d, "reading": reading(rows[2]["mean"]),
                                                     "same_size": {"invented_1200": same, "difference": d_same},
                                                     **without_copies([("fine", "plain_all"), ("fine", "real1200")])})
    show("Experiment 2", rows + d + [same, d_same])


def exp3():
    names = ["plain120", "plain720", "plain2880"] + (["plain_all"] if last_round() > 4 else [])
    rows = [summary(m, t) for m in ("small", "fine") for t in names]
    d = [pair((m, b), (m, a)) for m in ("small", "fine") for a, b in zip(names, names[1:])]
    cross = pair(("fine", "plain720"), ("small", names[-1]))
    small_sizes = ["plain720", "plain2880"] + (["base_plain"] if last_round() >= 6 else []) + (["plain_all"] if last_round() > 6 else [])
    against_real = [pair(("small", t), ("small", "real1200")) for t in small_sizes] + [pair(("fine", t), ("fine", "real1200")) for t in names[1:]]
    save_json(RESULTS / "exp3_how_many.json", {**stamp(), "scores": rows, "each_step": d, "fine_on_720_against_small_on_most": cross,
              "each_size_against_1200_real": against_real, "plain_messages_written": 720 * last_round()})
    show("Experiment 3", rows + d + [cross] + against_real)


def exp4():
    rows = [summary(m, t) for m in ("small", "fine") for t in ("plain2880", "templates2880")]
    d = [pair((m, "plain2880"), (m, "templates2880")) for m in ("small", "fine")]
    save_json(RESULTS / "exp4_written_vs_templates.json", {**stamp(), "scores": rows, "differences": d})
    show("Experiment 4", rows + d)


def handover_scores(conf, right, conf_off, t):
    """Answer only at or above t. Off-topic answers always count as wrong."""
    answered, wrong_off = conf >= t, conf_off >= t
    a, w = answered.sum(), wrong_off.sum() * len(conf) / len(conf_off)  # equal weight for travel and off-topic
    return {"answers_alone": float(answered.mean()), "right_when_it_answers": float(right[answered].mean()) if a else float("nan"),
            "off_topic_wrongly_answered": float(wrong_off.mean()),
            "answers_that_are_right_counting_off_topic": float(right[answered].sum() / (a + w)) if a + w else float("nan")}


def choose_threshold(conf, right, conf_off, grid=GRID):
    scores = [handover_scores(conf, right, conf_off, t) for t in grid]
    key = "answers_that_are_right_counting_off_topic"
    ok = [t for t, s in zip(grid, scores) if s[key] >= TARGET]
    if ok:
        return float(ok[0]), True
    usable = [(s[key], -t) for t, s in zip(grid, scores) if s["answers_alone"] >= 0.1]
    return float(-max(usable)[1]), False


def exp5():
    ev = eval_sets()
    y, ycal = truth(ev["real_test"]), truth(ev["cal_travel"])
    out = {**stamp(), "target": TARGET, "calibration_travel": len(ycal), "calibration_off_topic": len(ev["cal_off"]),
           "real_test": len(y), "real_off_topic": len(ev["real_off"]), "models": {}}
    rng = np.random.default_rng(0)
    picks = [(rng.integers(0, len(y), len(y)), rng.integers(0, len(ev["real_off"]), len(ev["real_off"]))) for _ in range(10000)]
    for model, name in (("small", "plain_all_90"), ("fine", "plain_all_90"), ("small", "real1200"), ("fine", "real1200")):
        seeds, curves, arrays = [], [], []
        for s in SEEDS[model]:
            r = get_run(model, name, s)
            conf, right = r["real_test"].max(1), r["real_test"].argmax(1) == y
            coff = r["real_off"].max(1)
            ccal, rcal, ocal = r["cal_travel"].max(1), r["cal_travel"].argmax(1) == ycal, r["cal_off"].max(1)
            t, reached = choose_threshold(ccal, rcal, ocal)
            seeds.append({"seed": s, "threshold": t, "reached_target_on_invented": reached,
                          "on_invented": handover_scores(ccal, rcal, ocal, t), "on_real": handover_scores(conf, right, coff, t)})
            curves.append([list(handover_scores(conf, right, coff, g).values()) for g in GRID])
            arrays.append((conf, right, coff, t))
        keys = list(seeds[0]["on_real"])
        mean = lambda where: {k: float(np.nanmean([s[where][k] for s in seeds])) for k in keys}
        boots = {k: [] for k in keys}
        for i, j in picks:
            got = [handover_scores(c[i], rt[i], o[j], t) for c, rt, o, t in arrays]
            for k in keys:
                boots[k].append(np.nanmean([g[k] for g in got]))
        always = float(np.mean([a[1].mean() for a in arrays]))
        curve = np.nan_to_num(np.nanmean(np.array(curves, dtype=float), axis=0), nan=-1)
        out["models"][f"{model} on {name}"] = {
            "thresholds": [s["threshold"] for s in seeds], "reached_target_on_every_seed": all(s["reached_target_on_invented"] for s in seeds),
            "on_invented": mean("on_invented"), "on_real": mean("on_real"),
            "on_real_range_95": {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in boots.items()},
            "if_it_always_answers": {"right": always, "off_topic_wrongly_answered": 1.0, "answers_that_are_right_counting_off_topic": always / 2},
            "accuracy_on_held_out_invented": float(np.mean([(get_run(model, name, s)["cal_travel"].argmax(1) == ycal).mean() for s in SEEDS[model]])),
            "by_seed": seeds, "curve": {"threshold": GRID.tolist(), **{k: curve[:, n].tolist() for n, k in enumerate(keys)}}}
        m = out["models"][f"{model} on {name}"]
        print(f"Experiment 5  {model} on {name}: thresholds {m['thresholds']} reached {m['reached_target_on_every_seed']}")
        print("   invented", {k: round(v, 3) for k, v in m["on_invented"].items()})
        print("   real    ", {k: round(v, 3) for k, v in m["on_real"].items()}, "always answers:", round(always, 3))
    save_json(RESULTS / "exp5_handover.json", out)


def exp5_finer():
    """After the fact, suggested by Review B: the same rule, but every confidence value is allowed as a threshold, not only steps of 0.01."""
    ev = eval_sets()
    y, ycal = truth(ev["real_test"]), truth(ev["cal_travel"])
    rng = np.random.default_rng(0)
    nr, no, nc, nk = len(y), len(ev["real_off"]), len(ycal), len(ev["cal_off"])
    picks = [(rng.integers(0, nr, nr), rng.integers(0, no, no)) for _ in range(2000)]
    out = {**stamp(), "note": "Not planned. Added after an independent reviewer showed that the 0.01 steps of the planned rule caused most of the swing between runs.", "models": {}}
    for model, name in (("small", "plain_all_90"), ("fine", "plain_all_90"), ("small", "real1200"), ("fine", "real1200")):
        seeds, arrays, cal = [], [], []
        for s in SEEDS[model]:
            r = get_run(model, name, s)
            ccal, rcal, ocal = r["cal_travel"].max(1), r["cal_travel"].argmax(1) == ycal, r["cal_off"].max(1)
            t, reached = choose_threshold(ccal, rcal, ocal, np.unique(np.r_[ccal, ocal]))
            conf, right, coff = r["real_test"].max(1), r["real_test"].argmax(1) == y, r["real_off"].max(1)
            arrays.append((conf, right, coff, t))
            cal.append((ccal, rcal, ocal))
            again = []  # how much does the choice move with other invented messages of the same kind?
            for _ in range(200):
                i, j = rng.integers(0, nc, nc), rng.integers(0, nk, nk)
                t2, _ok = choose_threshold(ccal[i], rcal[i], ocal[j], np.unique(np.r_[ccal[i], ocal[j]]))
                again.append(float((conf >= t2).mean()))
            seeds.append({"seed": s, "threshold": t, "reached_target_on_invented": reached, "on_invented": handover_scores(ccal, rcal, ocal, t),
                          "on_real": handover_scores(conf, right, coff, t),
                          "answers_alone_if_the_invented_messages_were_redrawn": [float(np.percentile(again, 5)), float(np.percentile(again, 95))]})
        keys = list(seeds[0]["on_real"])
        boots = {k: [np.nanmean([handover_scores(c[i], rt[i], o[j], t)[k] for c, rt, o, t in arrays]) for i, j in picks] for k in keys}
        m = {"reached_target_on_every_seed": all(s["reached_target_on_invented"] for s in seeds),
             **{w: {k: float(np.nanmean([s[w][k] for s in seeds])) for k in keys} for w in ("on_invented", "on_real")},
             "on_real_range_95": {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in boots.items()}, "by_seed": seeds}
        key, r2, gap = "answers_that_are_right_counting_off_topic", np.random.default_rng(1), []
        for i, j in picks:
            a, b = r2.integers(0, nc, nc), r2.integers(0, nk, nk)
            gap.append(np.nanmean([handover_scores(c[i], rt[i], o[j], t)[key] - handover_scores(cc[a], rc[a], oc[b], t)[key] for (c, rt, o, t), (cc, rc, oc) in zip(arrays, cal)]))
        m["real_minus_invented"] = {"difference": m["on_real"][key] - m["on_invented"][key], "range_95": [float(np.percentile(gap, 2.5)), float(np.percentile(gap, 97.5))]}
        m["invented_messages_answered_by_run"] = [int((cc >= t).sum()) for (_, _, _, t), (cc, _, _) in zip(arrays, cal)]
        print("   real minus invented", m["real_minus_invented"], "answered", m["invented_messages_answered_by_run"])
        out["models"][f"{model} on {name}"] = m
        print(f"Finer threshold  {model} on {name}: reached {m['reached_target_on_every_seed']}", {k: round(v, 3) for k, v in m["on_real"].items()})
        for s in seeds:
            print("    ", round(s["threshold"], 5), {k: round(v, 3) for k, v in s["on_real"].items()}, "redrawn", [round(v, 2) for v in s["answers_alone_if_the_invented_messages_were_redrawn"]])
    # is a test made of invented messages easier or harder than the real one?
    out["invented_test_against_real_test"] = {}
    for model in ("small", "fine"):
        inv = np.mean([get_run(model, "plain_all_90", s)["cal_travel"].argmax(1) == ycal for s in SEEDS[model]], axis=0)
        real = np.mean([get_run(model, "plain_all_90", s)["real_test"].argmax(1) == y for s in SEEDS[model]], axis=0)
        gap = [inv[rng.integers(0, nc, nc)].mean() - real[rng.integers(0, nr, nr)].mean() for _ in range(10000)]
        out["invented_test_against_real_test"][model] = {"on_invented": float(inv.mean()), "on_real": float(real.mean()), "difference": float(inv.mean() - real.mean()),
                                                         "range_95": [float(np.percentile(gap, 2.5)), float(np.percentile(gap, 97.5))]}
        print("   invented test against real test", model, out["invented_test_against_real_test"][model])
    save_json(RESULTS / "exp5b_finer_threshold.json", out)


def exp5_unseen():
    """Not planned, suggested by Review C: choose the finer threshold on half of the invented messages and score the other half."""
    key, ev = "answers_that_are_right_counting_off_topic", eval_sets()
    ycal, y, out = truth(ev["cal_travel"]), truth(ev["real_test"]), {**stamp(), "note": "Not planned. 200 random splits per training run. The threshold is chosen on one half of the invented messages. "
           "The other half was not used to choose it. The real scores use the same thresholds.", "models": {}}
    for model in ("small", "fine"):
        rng, unseen, real = np.random.default_rng(2), [], []
        for s in SEEDS[model]:
            r = get_run(model, "plain_all_90", s)
            c, ok, o = r["cal_travel"].max(1), r["cal_travel"].argmax(1) == ycal, r["cal_off"].max(1)
            cr, okr, off = r["real_test"].max(1), r["real_test"].argmax(1) == y, r["real_off"].max(1)
            for _ in range(200):
                p, q = rng.permutation(len(c)), rng.permutation(len(o))
                a, b, d, e = p[::2], p[1::2], q[::2], q[1::2]
                t, _ = choose_threshold(c[a], ok[a], o[d], np.unique(np.r_[c[a], o[d]]))
                unseen.append(handover_scores(c[b], ok[b], o[e], t)[key])
                real.append(handover_scores(cr, okr, off, t)[key])
        out["models"][model] = {"unseen_invented_mean": float(np.mean(unseen)), "unseen_invented_5th_to_95th_percentile": [float(np.percentile(unseen, q)) for q in (5, 95)],
                                "share_of_splits_under_the_goal": float(np.mean(np.array(unseen) < TARGET)), "real_mean": float(np.mean(real)),
                                "real_5th_to_95th_percentile": [float(np.percentile(real, q)) for q in (5, 95)]}
        print(model, out["models"][model])
    save_json(RESULTS / "exp5c_unseen_invented.json", out)


def exp4_harder():
    """Not planned, suggested by Review B: the same small networks on trickier wording. Rounds 5 and later were never trained on here."""
    later = [r for n in range(5, last_round() + 1) for r in load_set(f"round_{n:02d}")]
    tests = {"later rounds": later, "sealed attack": load_set("attack_b")}
    out = {**stamp(), "note": "Not planned. Rounds 5 and later come from the same writers as the written set, so that set has a home advantage there. "
                              "The sealed attack was aimed at a network trained on the written set, so it is at a disadvantage there.", "scores": {}, "written_minus_templates": {}}
    right = {}
    for name in ("plain2880", "templates2880", "real1200"):
        nets = [train.SmallNet(s).fit(texts(r), [x["intent"] for x in r]) for s in SEEDS["small"] for r in [training_set(name, s)]]
        for t, rows in tests.items():
            right[name, t] = np.array([n.proba(texts(rows)).argmax(1) == truth(rows) for n in nets], dtype=float)
            kinds = np.array([r["difficulty"] for r in rows])
            out["scores"][f"{name} on {t}"] = {"messages": len(rows), "mean": float(right[name, t].mean()), "range_95": boot_range(right[name, t].mean(0)),
                                               **{k: float(right[name, t][:, kinds == k].mean()) for k in sorted(set(kinds)) if t == "later rounds"}}
    for t in tests:
        out["written_minus_templates"][t] = compare(right["plain2880", t], right["templates2880", t])
    save_json(RESULTS / "exp4b_harder_wording.json", out)
    print(json.dumps(out["scores"], indent=1), json.dumps(out["written_minus_templates"], indent=1))


def exp6():
    names = ["plain2880", "base_repair", "base_plain"]
    tests = ["real_test", "attack_a", "attack_b"]
    rows = [summary("small", t, on) for on in tests for t in names]
    d = [pair(("small", "base_repair"), ("small", "base_plain"), on) for on in tests]
    d += [pair(("small", t), ("small", "plain2880"), on) for on in tests for t in ("base_repair", "base_plain")]
    fine = [s for s in SEEDS["fine"] if all((PREDS / f"fine__{t}__s{s}.npz").exists() for t in names[1:])]
    if fine:  # the fine-tuned model joins with the runs there was time for
        keep, SEEDS["fine"] = SEEDS["fine"], fine
        rows += [summary("fine", t, on) for on in tests for t in names[1:]]
        d += [pair(("fine", "base_repair"), ("fine", "base_plain"), on) for on in tests]
        SEEDS["fine"] = keep
    save_json(RESULTS / "exp6_attack_and_repair.json", {**stamp(), "note": "attack_a was read for the diagnosis, attack_b was sealed. The attackers kept messages that fool the base "
                                                                "network, so its attack score is low by design and any new network looks better on them",
                                                        "deciding_comparisons": "small network, repair against plain, on attack_b and on real_test",
                                                        "scores": rows, "differences": d})
    show("Experiment 6", rows + d)


def flipped_labels(rows, seed, share=0.04):
    rng = random.Random(seed)
    key = {}
    for r in rng.sample(rows, round(share * len(rows))):
        key[r["id"]] = rng.choice([l for l in LABELS if l != r["intent"]])
    return key


def loss_ranking(rows, labels, seed=0, folds=5):
    """Loss of each message from a network that did not train on it. Highest first."""
    order = np.random.default_rng(seed).permutation(len(rows))
    loss, guess = np.zeros(len(rows)), np.zeros(len(rows), dtype=int)
    y = np.array([LABEL_ID[l] for l in labels])
    for part in np.array_split(order, folds):
        rest = np.setdiff1d(order, part)
        m = train.SmallNet(seed).fit([rows[i]["text"] for i in rest], [labels[i] for i in rest])
        p = m.proba([rows[i]["text"] for i in part])
        loss[part] = -np.log(p[np.arange(len(part)), y[part]] + 1e-9)
        guess[part] = p.argmax(1)
    return loss, guess


def second_choice(rows, folds=5):
    """For each message, the likeliest wrong label according to a network that did not train on it."""
    order, out = np.random.default_rng(1).permutation(len(rows)), {}
    for part in np.array_split(order, folds):
        rest = np.setdiff1d(order, part)
        p = train.SmallNet(1).fit([rows[i]["text"] for i in rest], [rows[i]["intent"] for i in rest]).proba([rows[i]["text"] for i in part])
        for i, q in zip(part, p):
            q[LABEL_ID[rows[i]["intent"]]] = -1
            out[rows[i]["id"]] = LABELS[int(q.argmax())]
    return out


def exp7():
    rows = training_set("plain2880")
    draws = []
    for flip_seed in range(5):
        key = flipped_labels(rows, flip_seed)
        labels = [key.get(r["id"], r["intent"]) for r in rows]
        loss, guess = loss_ranking(rows, labels)
        order = np.argsort(-loss)
        hit = np.array([rows[i]["id"] in key for i in order])
        found = np.cumsum(hit) / len(key)
        at = lambda share: float(found[round(share * len(rows)) - 1])
        draws.append({"flip_seed": flip_seed, "flipped": len(key), "found_in_top_4": at(0.04), "found_in_top_8": at(0.08)})
        if flip_seed == 0:
            save_json(SEALED / "flip_key.json", {"seed": 0, "wrong_label_given": key})
            curve = {"share_read": [i / 200 for i in range(1, 101)], "share_found": [at(i / 200) for i in range(1, 101)]}
            top = [{"id": rows[i]["id"], "text": rows[i]["text"], "label": rows[i]["intent"], "network_guess": LABELS[guess[i]],
                    "loss": round(float(loss[i]), 2)} for i in order if rows[i]["id"] not in key][:20]
    # After the fact, suggested by Review B: mistakes that look right. Flip the same messages to the wrong label the network finds likeliest.
    clean_guess = second_choice(rows)
    key = {i: clean_guess[i] for i in flipped_labels(rows, 0)}
    loss, _ = loss_ranking(rows, [key.get(r["id"], r["intent"]) for r in rows])
    found = np.cumsum([rows[i]["id"] in key for i in np.argsort(-loss)]) / len(key)
    lookalike = {"flipped": len(key), "found_in_top_4": float(found[round(0.04 * len(rows)) - 1]), "found_in_top_8": float(found[round(0.08 * len(rows)) - 1])}
    print("  lookalike mistakes", lookalike)
    out = {**stamp(), "messages": len(rows), "main": draws[0], "lookalike_mistakes_not_planned": lookalike, "random_would_find": {"top_4": 0.04, "top_8": 0.08},
           "five_draws": {k: [d[k] for d in draws] for k in ("found_in_top_4", "found_in_top_8")}, "curve": curve,
           "highest_loss_not_flipped": top}
    save_json(RESULTS / "exp7_wrong_labels.json", out)
    print("Experiment 7", out["main"], out["five_draws"])
    for t in top:
        print("   ", t["loss"], t["id"], "| guess", t["network_guess"], "|", t["text"])


def extra():
    """Everything invented together, repair included. Not the main number."""
    rows = [summary("small", t, on) for on in ("real_test", "attack_b") for t in ("plain_all", "all_plus_repair")]
    d = [pair(("small", "all_plus_repair"), ("small", "plain_all"), on) for on in ("real_test", "attack_b")]
    save_json(RESULTS / "extra_all_plus_repair.json", {**stamp(), "scores": rows, "differences": d})
    show("Everything invented", rows + d)


def attacker_net():
    """The network the attackers may try messages on: the base, seed 0."""
    rows = training_set("plain2880")
    path = RESULTS.parent / "models" / "small_base.npz"
    train.SmallNet(0).fit(texts(rows), [r["intent"] for r in rows]).save(path)
    print("saved models/small_base.npz, trained on", len(rows))


def details():
    if not OPENED.exists():
        sys.exit("Details stay sealed until all writing is finished.")
    y = truth(eval_sets()["real_test"])
    out = {**stamp()}
    for model in ("small", "fine"):
        for name in ("plain_all", "real1200"):
            guess = np.array([get_run(model, name, s)["real_test"].argmax(1) for s in SEEDS[model]])
            out[f"{model} on {name}"] = {
                "right_by_intent": {l: float((guess[:, y == i] == i).mean()) for i, l in enumerate(LABELS)},
                "most_common_mistakes": sorted(({"true": LABELS[a], "guessed": LABELS[b], "per_seed": float((guess[:, y == a] == b).sum() / len(guess))}
                                                for a in range(12) for b in range(12) if a != b), key=lambda d: -d["per_seed"])[:8]}
    save_json(RESULTS / "details_by_intent.json", out)
    print(json.dumps(out, indent=1))


STAGE2 = [exp1, exp2, exp3, exp4, exp4_harder, exp5, exp5_finer, exp7]
COMMANDS = {f.__name__: [f] for f in (tune, exp1, exp1_one_letter, exp2, exp3, exp4, exp4_harder, exp5, exp5_finer, exp5_unseen, exp6, exp7, extra, attacker_net, details)} | {"stage2": STAGE2, "stage3": [exp6]}

if __name__ == "__main__":
    leak_check.main()  # always first, so no copy of a real message can slip into training
    for word in sys.argv[1:] or ["stage2"]:
        if word != "tune" and not SETTINGS.exists():
            sys.exit("Choose the settings first: python scripts/run_experiments.py tune")
        for f in COMMANDS[word]:
            f()
