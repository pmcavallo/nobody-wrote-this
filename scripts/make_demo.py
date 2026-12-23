"""Save the small networks for the repo and build docs/index.html, the demo, with the weights inside.

The demo network is the handover model (seed 0): 90% of the plain rounds, settings chosen on invented messages.
If Node is on this computer, the page's own code is checked against Python on 50 invented messages.
It needs the messages, which are not published. It stays here as a record of the method.
"""
import base64
import json
import shutil
import subprocess

import numpy as np

import run_experiments as rx
from assemble import calibration, training_set
from common import INTENTS, LABELS, RESULTS, ROOT, load_json, save_json
from train import SavedNet, SmallNet


def show(share):
    return f"{share:.1%}".replace(".0%", "%")


def mode(name, cut, real):
    n = lambda share, total: f"{round(share * total):,} of {total:,}"
    return {"name": name, "cut": cut, "stats": [
        [f"{show(real['answers_alone'])}", f"of real requests answered alone ({n(real['answers_alone'], 600)})"],
        [f"{show(real['right_when_it_answers'])}", "of those answers were right"],
        [f"{show(real['off_topic_wrongly_answered'])}", f"of off-topic messages wrongly answered ({n(real['off_topic_wrongly_answered'], 1100)})"]],
        "overall": f"If half of all messages are off topic, and any answer to those is a mistake, {show(real['answers_that_are_right_counting_off_topic'])} of its answers were right. The goal was 95%."}


def main():
    rows = training_set("plain_all_90")
    net = SmallNet(0).fit([r["text"] for r in rows], [r["intent"] for r in rows])
    path = ROOT / "models" / "small_handover.npz"
    net.save(path)
    saved = SavedNet(path)
    # Balanced: the finer threshold of the same network (seed 0), rounded down to two decimals, and scored at exactly that setting
    start = np.floor(1e4 * load_json(RESULTS / "exp5b_finer_threshold.json")["models"]["small on plain_all_90"]["by_seed"][0]["threshold"]) / 1e4
    run, y = rx.get_run("small", "plain_all_90", 0), rx.truth(rx.eval_sets()["real_test"])
    on_real = lambda t: rx.handover_scores(run["real_test"].max(1), run["real_test"].argmax(1) == y, run["real_off"].max(1), t)
    # Careful: the same rule on the same invented messages, with a goal of 97% instead of 95%, rounded down to three decimals
    ycal, ccal, ocal = rx.truth(rx.eval_sets()["cal_travel"]), run["cal_travel"].max(1), run["cal_off"].max(1)
    careful = next(t for t in np.unique(np.r_[ccal, ocal]) if rx.handover_scores(ccal, run["cal_travel"].argmax(1) == ycal, ocal, t)["answers_that_are_right_counting_off_topic"] >= 0.97)
    settings = {"Careful": float(np.floor(1e5 * float(careful)) / 1e5), "Balanced": float(start), "Always answers": 0.0}
    real = {name: on_real(t) for name, t in settings.items()}
    b64 = lambda a: base64.b64encode(np.asarray(a, dtype="<f4").tobytes()).decode()
    fill = {
        "__N_TRAIN__": f"{len(rows):,}", "__LABELS__": json.dumps(LABELS),
        "__NAMES__": json.dumps(list(INTENTS.values())), "__VOCAB__": json.dumps(list(saved.vocab), ensure_ascii=False).replace("</", "<\\/"),
        "__IDF__": b64(saved.idf), "__W1__": b64(saved.w1), "__B1__": b64(saved.b1), "__W2__": b64(saved.w2), "__B2__": b64(saved.b2),
        "__MODES__": json.dumps([mode(name, t, real[name]) for name, t in settings.items()]),
    }
    page = (ROOT / "scripts" / "demo_template.html").read_text(encoding="utf-8")
    for k, v in fill.items():
        page = page.replace(k, v)
    out = ROOT / "docs" / "index.html"
    out.write_text(page, encoding="utf-8", newline="\n")
    print(f"docs/index.html: {out.stat().st_size / 1e6:.1f} MB, trained on {len(rows)} messages")
    if shutil.which("node"):
        texts = [r["text"] for r in calibration()[0][:50]]
        code = ("const s=require('fs').readFileSync('docs/index.html','utf8').split('<script>')[1].split('</scr'+'ipt>')[0];const m={exports:{}};"
                "new Function('module',s)(m);const t=JSON.parse(require('fs').readFileSync(0,'utf8'));"
                "console.log(JSON.stringify(t.map(x=>m.exports.predict(x).p)))")
        js = subprocess.run(["node", "-e", code], input=json.dumps(texts), capture_output=True, text=True, encoding="utf-8", cwd=ROOT, check=True)
        gap = float(np.abs(np.array(json.loads(js.stdout)) - net.proba(texts)).max())
        save_json(RESULTS / "demo_check.json", {**rx.stamp(), "messages": len(texts), "largest_difference_from_python": gap, "settings": {name: {"sure_at_least": t, "on_real": real[name]} for name, t in settings.items()}, "same": gap < 0.001})
        print("largest difference between the page and Python on 50 messages:", gap)
        assert gap < 0.001


if __name__ == "__main__":
    main()
