"""Save the small networks for the repo and build docs/index.html, the demo, with the weights inside.

The demo network is the handover model (seed 0): 90% of the plain rounds, threshold chosen on invented messages.
If Node is on this computer, the page's own code is checked against Python on 50 invented messages.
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


def main():
    rows = training_set("plain_all_90")
    net = SmallNet(0).fit([r["text"] for r in rows], [r["intent"] for r in rows])
    path = ROOT / "models" / "small_handover.npz"
    net.save(path)
    saved = SavedNet(path)
    # the finer threshold of the same network (seed 0), rounded down to what the slider can show, and scored at exactly that setting
    start = np.floor(1e4 * load_json(RESULTS / "exp5b_finer_threshold.json")["models"]["small on plain_all_90"]["by_seed"][0]["threshold"]) / 1e4
    run, y = rx.get_run("small", "plain_all_90", 0), rx.truth(rx.eval_sets()["real_test"])
    real = rx.handover_scores(run["real_test"].max(1), run["real_test"].argmax(1) == y, run["real_off"].max(1), start)
    b64 = lambda a: base64.b64encode(np.asarray(a, dtype="<f4").tobytes()).decode()
    fill = {
        "__N_TRAIN__": f"{len(rows):,}", "__THRESHOLD__": f"{100 * start:g}", "__LABELS__": json.dumps(LABELS),
        "__NAMES__": json.dumps(list(INTENTS.values())), "__VOCAB__": json.dumps(list(saved.vocab), ensure_ascii=False).replace("</", "<\\/"),
        "__IDF__": b64(saved.idf), "__W1__": b64(saved.w1), "__B1__": b64(saved.b1), "__W2__": b64(saved.w2), "__B2__": b64(saved.b2),
        "__REAL_TEXT__": (f"Tested with the slider at {100 * start:g} on 600 requests written by paid crowd workers, it answered {real['answers_alone']:.0%} by itself and "
                          f"was right {real['right_when_it_answers']:.0%} of the time when it did. It also answered {real['off_topic_wrongly_answered']:.0%} "
                          f"of 1,100 off-topic messages that it should have handed over. Counting those as mistakes, {real['answers_that_are_right_counting_off_topic']:.0%} of its answers "
                          "were right if half of all messages are off topic. The goal was 95%, so it is still a little too sure of itself."),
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
        save_json(RESULTS / "demo_check.json", {**rx.stamp(), "messages": len(texts), "largest_difference_from_python": gap, "slider_start": float(100 * start), "at_that_setting": real, "same": gap < 0.001})
        print("largest difference between the page and Python on 50 messages:", gap)
        assert gap < 0.001


if __name__ == "__main__":
    main()
