"""Run the demo page's own code in Node with a very small stand-in for a browser. Skipped if Node or the page is missing."""
import json
import shutil
import subprocess

import pytest

from common import ROOT

PAGE = ROOT / "docs" / "index.html"
CODE = r"""
const s=require('fs').readFileSync('docs/index.html','utf8').split('<script>')[1].split('</scr'+'ipt>')[0];
const el=()=>({style:{},kids:[],_h:{},textContent:'',className:'',append(...k){this.kids.push(...k)},replaceChildren(){this.kids=[]},addEventListener(e,f){this._h[e]=f}});
const ids={};const document={getElementById:i=>ids[i]||(ids[i]=el()),createElement:el};
ids.th=el();ids.th.value=process.argv[1];ids.msg=el();ids.msg.value='';
new Function('document','module',s)(document,{});
const out=ids.examples.kids.map(b=>{b.onclick();return [b.textContent,ids.verdict.className,ids.verdict.kids[0].textContent,ids.bars.kids.length]});
ids.msg.value='zzxqv';ids.msg._h.input();out.push(['zzxqv',ids.verdict.className,ids.verdict.kids[0].textContent,ids.bars.kids.length]);
console.log(JSON.stringify(out));
"""


@pytest.mark.skipif(not shutil.which("node") or not PAGE.exists(), reason="needs Node and the built page")
def test_buttons_threshold_and_handover():
    run = lambda t: json.loads(subprocess.run(["node", "-e", CODE, t], capture_output=True, text=True, encoding="utf-8", cwd=ROOT, check=True).stdout)
    low, high = run("0"), run("99")
    assert len(low) == 6 and all(r[3] == 3 for r in low)
    assert [r[1] for r in low[:5]] == ["go"] * 5 and low[0][2] == "You want to report or find a missing bag."
    assert low[5][1] == "stop" and low[5][2] == "Let me get a person."
    assert high[4][1] == "stop"
