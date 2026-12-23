"""Run the demo page's own code in Node with a very small stand-in for a browser. Skipped if Node or the page is missing."""
import json
import shutil
import subprocess

import pytest

from common import ROOT

PAGE = ROOT / "docs" / "index.html"
CODE = r"""
const s=require('fs').readFileSync('docs/index.html','utf8').split('<script>')[1].split('</scr'+'ipt>')[0];
const el=()=>({style:{},attrs:{},setAttribute(k,v){this.attrs[k]=v},kids:[],_h:{},textContent:'',className:'',append(...k){this.kids.push(...k)},replaceChildren(){this.kids=[]},addEventListener(e,f){this._h[e]=f}});
const ids={};const document={getElementById:i=>ids[i]||(ids[i]=el()),createElement:el};
ids.th=el();ids.msg=el();ids.msg.value='';const want=process.argv[1];
new Function('document','module',s)(document,{});
if(want==='slider'){ids.th.value='40';ids.th._h.input()}else ids.modes.kids.find(b=>b.textContent===want).onclick();
const out=ids.examples.kids.map(b=>{b.onclick();return [b.textContent,ids.verdict.className,ids.verdict.kids[0].textContent,ids.bars.kids.length]});
ids.msg.value='zzxqv';ids.msg._h.input();out.push(['zzxqv',ids.verdict.className,ids.verdict.kids[0].textContent,ids.bars.kids.length]);
console.log(JSON.stringify({out,text:ids.thtext.textContent,hidden:ids.tested.hidden,stats:ids.stats.kids.map(d=>d.kids[0].textContent),pressed:ids.modes.kids.filter(b=>b.attrs['aria-pressed']==='true').map(b=>b.textContent)}));
"""


@pytest.mark.skipif(not shutil.which("node") or not PAGE.exists(), reason="needs Node and the built page")
def test_buttons_threshold_and_handover():
    run = lambda t: json.loads(subprocess.run(["node", "-e", CODE, t], capture_output=True, text=True, encoding="utf-8", cwd=ROOT, check=True).stdout)
    always, balanced, careful, slider = run("Always answers"), run("Balanced"), run("Careful"), run("slider")
    assert len(always["out"]) == 7 and all(r[3] == 3 for r in always["out"])
    assert [r[1] for r in always["out"]] == ["go"] * 7 and always["out"][0][2] == "You want to report or find a missing bag."
    for r in (balanced, careful):
        assert r["out"][6][1] == "stop" and r["out"][6][2] == "Let me get a person."  # words it has never seen
        assert r["out"][1][1] == "stop" and r["out"][4][1] == "stop"  # a travel message handed over, and an off-topic one
        assert r["out"][5][1] == "go"  # the example that fools it
    # the numbers on the page are the ones in the results file
    saved = json.loads((ROOT / "results" / "demo_check.json").read_text(encoding="utf-8"))["settings"]
    for name, r in (("Always answers", always), ("Balanced", balanced), ("Careful", careful)):
        s = saved[name]["on_real"]
        assert r["pressed"] == [name] and not r["hidden"]
        assert r["stats"] == [f"{s[k]:.1%}".replace(".0%", "%") for k in ("answers_alone", "right_when_it_answers", "off_topic_wrongly_answered")]
    assert saved["Careful"]["sure_at_least"] > saved["Balanced"]["sure_at_least"] == 0.9998
    assert slider["hidden"] and slider["pressed"] == [] and "99.00%" in slider["text"]  # no tested numbers for a setting nobody tested
