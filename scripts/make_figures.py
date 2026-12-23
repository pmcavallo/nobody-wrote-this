"""Draw the five figures from the results files. Titles are built from the numbers, so they cannot disagree with them.

Colors: blue is always invented data, orange is always real data, gray is everything else (Okabe-Ito, color-blind safe).
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from common import RESULTS, ROOT, load_json

INVENTED, REAL, GRAY, INK, SOFT = "#0072B2", "#D55E00", "#8A8F98", "#1d2430", "#5b6472"
OUT = ROOT / "docs" / "figures"
plt.rcParams.update({"font.size": 12, "font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT,
                     "ytick.color": SOFT, "axes.edgecolor": "#c9ccd2", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 15, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 14, "figure.facecolor": "white"})
NAME = {"small": "Small network", "fine": "Fine-tuned model"}


def pct(x):
    return f"{100 * x:.1f}%"


def save(fig, name, note):
    fig.text(0.01, 0.005, note, fontsize=9.5, color=SOFT, ha="left", va="bottom")
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=150)
    plt.close(fig)


def err(r):
    return [[r["mean"] * 100 - r["range_95"][0] * 100], [r["range_95"][1] * 100 - r["mean"] * 100]]


def main_chart():
    d = load_json(RESULTS / "exp2_knows_english.json")
    s = {(r["model"], r["trained_on"]): r for r in d["scores"]}
    order = [("small", "real1200"), ("small", "plain_all"), ("fine", "real1200"), ("fine", "plain_all")]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    for y, key in zip([3.6, 2.8, 1.4, 0.6], order):
        r = s[key]
        real = key[1] == "real1200"
        ax.barh(y, 100 * r["mean"], height=0.62, color=REAL if real else INVENTED)
        ax.errorbar(100 * r["mean"], y, xerr=err(r), color=INK, lw=1.4, capsize=4)
        ax.text(100 * r["range_95"][1] + 1.2, y, pct(r["mean"]), va="center", fontweight="bold")
        ax.text(1.5, y, f"trained on {r['n_train']:,} {'real' if real else 'invented'} messages", va="center", color="white", fontsize=11)
    ax.axvline(100 / 12, color=INK, lw=1, ls=":")
    ax.text(100 / 12 + 0.6, 4.12, "guessing, 8.3%", fontsize=10, color=SOFT)
    ax.set_yticks([3.2, 1.0], ["Small network", "Fine-tuned model"], color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set(xlim=(0, 108), ylim=(0.1, 4.35), xlabel="Right answers on 600 messages from real people (%)")
    small, fine = s[("small", "plain_all")]["mean"], s[("fine", "plain_all")]["mean"]
    fig.suptitle(f"Trained only on invented messages, the small network gets {pct(small)} right\nand a model that already knew English gets {pct(fine)}", x=0.01, ha="left", fontweight="bold", fontsize=15)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, "main_comparison.png", "Black lines: 95% range from resampling the test messages. Training data is synthetic.")


def size_curve():
    d = load_json(RESULTS / "exp3_how_many.json")
    ref = {r["model"]: r["mean"] for r in load_json(RESULTS / "exp2_knows_english.json")["scores"] if r["trained_on"] == "real1200"}
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.9), sharey=True)
    first_last = {}
    for ax, m in zip(axes, ("small", "fine")):
        rows = [r for r in d["scores"] if r["model"] == m]
        x, y = [r["n_train"] for r in rows], [100 * r["mean"] for r in rows]
        first_last[m] = rows
        ax.errorbar(x, y, yerr=[[a[0][0] for a in map(err, rows)], [a[1][0] for a in map(err, rows)]], color=INVENTED, marker="o", ms=8, lw=2, capsize=3)
        for a, r in zip(x, rows):
            ax.annotate(pct(r["mean"]), (a, 100 * r["range_95"][0]), textcoords="offset points", xytext=(0, -16), ha="center", fontsize=11)
        ax.axhline(100 * ref[m], color=REAL, lw=2, ls="--")
        ax.text(x[0], 100 * ref[m] + 1, f"1,200 real messages, {pct(ref[m])}", color=INK, fontsize=10.5, va="bottom")
        ax.set_xscale("log")
        ax.set_xticks(x, [f"{v:,}" for v in x])
        ax.minorticks_off()
        ax.set(xlim=(x[0] * 0.65, x[-1] * 1.6), xlabel="Invented training messages")
        ax.text(0, 1.02, NAME[m], transform=ax.transAxes, fontweight="bold", fontsize=12)
    axes[0].set(ylim=(20, 103), ylabel="Right on real messages (%)")
    axes[0].grid(axis="y", color="#eceef1"), axes[1].grid(axis="y", color="#eceef1")
    a, b = first_last["small"][-1], first_last["fine"][1]
    word = {"first is higher": "beat", "first is lower": "do worse than", "no clear difference": "do about as well as"}[d["fine_on_720_against_small_on_most"]["verdict"]]
    fig.suptitle(f"{b['n_train']:,} invented messages with a model that knows English ({pct(b['mean'])})\n"
                 f"{word} {a['n_train']:,} with a small network ({pct(a['mean'])})",
                 x=0.01, ha="left", fontweight="bold", fontsize=15)
    fig.tight_layout(rect=(0, 0.04, 1, 0.99))
    save(fig, "size_curve.png", "Vertical lines: 95% range. The horizontal scale is stretched for small sizes (log scale).")


def handover_chart():
    planned, finer = load_json(RESULTS / "exp5_handover.json")["models"], load_json(RESULTS / "exp5b_finer_threshold.json")["models"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, m in zip(axes, ("small", "fine")):
        for y, d, col in ((1, planned, GRAY), (0, finer, INVENTED)):
            r = d[f"{m} on plain_all_90"]
            alone = [100 * run["on_real"]["answers_alone"] for run in r["by_seed"]]
            ax.plot([min(alone), max(alone)], [y, y], color=col, lw=2, alpha=0.6)
            ax.plot(alone, [y] * len(alone), "o", ms=11, color=col, mec="white", mew=1.5, zorder=4)
            ax.text(min(np.mean(alone), 74), y + 0.2, f"{pct(r['on_real']['answers_that_are_right_counting_off_topic'])} right overall", ha="center", fontsize=11, fontweight="bold")
        ax.set(xlim=(0, 100), ylim=(-0.5, 1.6), xlabel="Real travel requests answered alone (%)")
        ax.text(0, 1.03, NAME[m], transform=ax.transAxes, fontweight="bold")
        ax.grid(axis="x", color="#eceef1")
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks([1, 0], ["Threshold in steps\nof 0.01 (planned)", "Threshold at any\nvalue (added later)"])
    a = [100 * run["on_real"]["answers_alone"] for run in planned["fine on plain_all_90"]["by_seed"]]
    b = [100 * run["on_real"]["answers_alone"] for run in finer["fine on plain_all_90"]["by_seed"]]
    fig.suptitle(f"Rounding the threshold spread the fine-tuned runs from {min(a):.0f}% to {max(a):.0f}%.\nWithout rounding they land between {min(b):.0f}% and {max(b):.0f}%",
                 x=0.01, ha="left", fontweight="bold", fontsize=15)
    fig.tight_layout(rect=(0, 0.05, 1, 0.99))
    save(fig, "handover.png", "Dots: training runs. Goal: 95% right overall, with half the traffic off topic and off-topic answers counted as wrong.")


def repair_chart():
    path = RESULTS / "exp6_attack_and_repair.json"
    if not path.exists():
        return
    d = load_json(path)
    s = {(r["model"], r["trained_on"], r["tested_on"]): r for r in d["scores"]}
    diff = {x["tested_on"]: x for x in d["differences"] if x["first"] == "small on base_repair" and x["second"] == "small on base_plain"}
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
    names = [("plain2880", "Base only", GRAY), ("base_plain", "Base + more plain", "#7DB4D6"), ("base_repair", "Base + repair", INVENTED)]
    for ax, on, title in zip(axes, ("attack_b", "real_test"), ("Sealed attack messages", "Real messages")):
        for x, (key, label, col) in enumerate(names):
            r = s[("small", key, on)]
            ax.bar(x, 100 * r["mean"], width=0.62, color=col)
            ax.errorbar(x, 100 * r["mean"], yerr=err(r), color=INK, lw=1.4, capsize=4)
            ax.text(x, 100 * r["range_95"][1] + 2, pct(r["mean"]), ha="center", fontweight="bold")
        ax.set_xticks(range(3), [f"{l}\n{s[('small', k, on)]['n_train']:,}" for k, l, _ in names], fontsize=10.5)
        ax.text(0, 1.02, title, transform=ax.transAxes, fontweight="bold")
        ax.set_ylim(0, 105)
        ax.tick_params(axis="x", length=0)
    axes[0].set_ylabel("Small network, right (%)")

    def say(x, where):
        return f"no clear difference {where}" if x["verdict"] == "no clear difference" else f"{abs(100 * x['difference']):.1f} points {'better' if x['difference'] > 0 else 'worse'} {where}"
    fig.suptitle(f"Repair against the same amount of plain data:\n{say(diff['attack_b'], 'on new attacks')}, {say(diff['real_test'], 'on real people')}", x=0.01, ha="left", fontweight="bold", fontsize=15)
    fig.tight_layout(rect=(0, 0.04, 1, 0.99))
    save(fig, "attack_and_repair.png", "Black lines: 95% range. Under the bars: training messages. Attackers aimed at the base network, so its attack score is low by design.")


def label_chart():
    d = load_json(RESULTS / "exp7_wrong_labels.json")
    x, y = [100 * v for v in d["curve"]["share_read"]], [100 * v for v in d["curve"]["share_found"]]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.plot(x, y, color=INVENTED, lw=2.4)
    ax.plot(x, x, color=GRAY, lw=2, ls="--")
    ax.text(x[-1], y[-1] - 4, "messages with the highest loss first", ha="right", va="top")
    ax.text(x[-1], x[-1] + 5, "reading in random order", ha="right", color=SOFT)
    for cut, key in ((4, "found_in_top_4"), (8, "found_in_top_8")):
        v = 100 * d["main"][key]
        ax.plot(cut, v, "o", ms=9, color=INVENTED, mec="white", mew=2)
        ax.annotate(f"top {cut}%: {v:.0f}% found", (cut, v), textcoords="offset points", xytext=(12, -14), fontweight="bold")
    ax.set(xlim=(0, 50), ylim=(0, 105), xlabel="Share of the messages a person reads (%)", ylabel="Wrong labels found (%)")
    ax.grid(axis="y", color="#eceef1")
    ax.set_title(f"Reading only the 8% of messages the network finds hardest\nturns up {d['main']['found_in_top_8']:.0%} of the wrong labels")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, "wrong_labels.png", f"{d['main']['flipped']} of {d['messages']:,} labels were changed on purpose. The network never trained on the message it was judging.")


if __name__ == "__main__":
    for draw in (main_chart, size_curve, handover_chart, repair_chart, label_chart):
        draw()
    print("figures:", sorted(p.name for p in OUT.glob("*.png")))
