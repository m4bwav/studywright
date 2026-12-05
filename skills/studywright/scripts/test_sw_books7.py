"""Learning How to Learn (Oakley, Sejnowski, McConville) harvest: stuck card, break with return alarm,
teach-back and own test question (game.html), picture walk (lesson.html), and their lint (sw.py)."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import sw

HERE = Path(__file__).parent
TPL = HERE.parent / "templates"


def errs_quest(**extra):
    d = {"questions": [{"q": "a", "explain": "b"}]}
    d.update(extra)
    return sw.check_stuck_break(d)


def test_break_keys_absent_quiet():
    assert errs_quest() == []


def test_break_keys_valid():
    assert errs_quest(break_every=15, break_minutes=5) == []


def test_break_every_out_of_range():
    assert "break_every" in errs_quest(break_every=2)[0]
    assert errs_quest(break_every=True)


def test_break_minutes_needs_every():
    e = errs_quest(break_minutes=5)
    assert len(e) == 1 and "without 'break_every'" in e[0]


def test_break_minutes_with_null_every():
    assert errs_quest(break_every=None, break_minutes=5)


def test_break_every_not_below_questions_warns():
    sw.WARNS.clear()
    assert errs_quest(break_every=20) == []
    assert any("BREAK-RARE" in w for w in sw.WARNS)
    sw.WARNS.clear()


def test_misplaced_keys_flagged():
    quest = json.loads((HERE.parent / "decks" / "sample-states-of-matter.json").read_bytes())
    quest["preview"] = {"look": ["titles"]}
    assert any("'preview' is for lesson decks" in e for e in sw.check(quest))


def test_reteach_must_be_text():
    d = {"questions": [{"reteach": ""}, {"reteach": "Picture kids holding hands."}]}
    e = sw.check_stuck_break(d)
    assert e == ["q1: 'reteach' must be a non-empty string"]


def test_preview_rules():
    assert sw.check_preview({}) == []
    assert sw.check_preview({"preview": {"look": ["titles"], "question": "Why?", "seconds": 90}}) == []
    assert sw.check_preview({"preview": {}})
    assert "seconds" in sw.check_preview({"preview": {"look": ["x"], "seconds": 600}})[0]
    assert sw.check_preview({"preview": {"look": ["x"] * 7}})


def test_samples_check_clean():
    for p in sorted((HERE.parent / "decks").glob("sample-*.json")):
        assert sw.check(json.loads(p.read_bytes())) == [], p


HARNESS = r"""
const fs=require('fs'),vm=require('vm');const page=fs.readFileSync(process.argv[2],'utf8');
const a=page.indexOf('// Two kinds of stuck'),b=page.indexOf('\nfunction answer(',a);
const els={};const el=id=>els[id]||(els[id]={id,onclick:null,textContent:'',className:'',isConnected:true,value:'',classList:{toggle(){}},focus(){}});
const app={set innerHTML(v){this.h=v;for(const k in els)delete els[k];(v.match(/id="([^"]+)"/g)||[]).forEach(m=>el(m.slice(4,-1)))},get innerHTML(){return this.h}};
const timers=[];const out={next:0,finish:0,alarm:0};
const ctx={app,document:{getElementById:id=>els[id]||null},Date,Math,String,Set,JSON,
 setInterval:f=>{timers.push(f);return timers.length},clearInterval(){},
 next:()=>out.next++,finish:()=>out.finish++,hud:()=>'',esc:s=>String(s),Sound:{alarm:()=>out.alarm++},
 DECK:{break_every:3,break_minutes:1,questions:[{q:'Q1',topic:'T',choices:['x','y'],answer:0,explain:'E1',reteach:'R1 picture'},{q:'Q2',type:'type',accept:['z'],explain:'E2'}]}};
vm.createContext(ctx);vm.runInContext('var S={answered:0,restAt:0,breaks:[],stuck:[],stuckAsk:new Set()};'+page.slice(a,b).replace(/^const (Stuck|Rest)=/mg,'var $1=')+';this.S=S;',ctx);
const S=ctx.S,R={};
R.due=[0,1,2,3,4].map(n=>{S.answered=n;return ctx.Rest.due()});
S.answered=3;ctx.Stuck.after(0,'missed');R.askShown=/Did the example/.test(app.h);els.sn.onclick();R.reteach=/R1 picture/.test(app.h)&&/E1/.test(app.h);els.rn.onclick();
const n1=out.next;ctx.Stuck.after(0,'missed');R.askedOnce=out.next===n1+1;
ctx.Stuck.after(1,'skipped');els.sy.onclick();R.breakShown=/Break time/.test(app.h);R.breakWhy=S.breaks.at(-1).why;R.restAt=S.restAt;R.dueAfterBreak=ctx.Rest.due();
const realNow=Date.now;Date.now=()=>realNow()+61000;timers.at(-1)();R.alarm=out.alarm;R.backLabel=els.rback.textContent;els.rback.onclick();Date.now=realNow;R.backEarly=S.breaks.at(-1).back_early;
R.stuck=S.stuck.map(s=>[s.n,s.how,s.example_ok]);
ctx.wrapUp();R.teachShown=/Teach it back/.test(app.h)&&/own test question/.test(app.h);els.tby.onclick();els.myq.value=' Why does ice float? ';els.tbdone.onclick();R.teach=S.teach;R.myQ=S.myQ;R.finish=out.finish;
ctx.wrapUp();R.finishTwice=out.finish;
console.log(JSON.stringify(R));
"""


def run_node(page):
    node = shutil.which("node")
    if not node:
        return None
    with tempfile.TemporaryDirectory() as t:
        h = Path(t) / "h.js"
        h.write_bytes(HARNESS.encode("utf-8"))
        r = subprocess.run([node, str(h), str(page)], capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, r.stderr
        return json.loads(r.stdout)


def test_engine_stuck_break_teachback():
    R = run_node(TPL / "game.html")
    if R is None:
        return
    assert R["due"] == [False, False, False, True, True]
    assert R["askShown"] and R["reteach"] and R["askedOnce"]
    assert R["breakShown"] and R["breakWhy"] == "stuck" and R["restAt"] == 3 and R["dueAfterBreak"] is False
    assert R["alarm"] == 1 and "Back to the quest" in R["backLabel"] and R["backEarly"] is False
    assert R["stuck"] == [[1, "missed", False], [2, "skipped", True]]
    assert R["teachShown"] and R["teach"] is True and R["myQ"] == "Why does ice float?" and R["finish"] == 1
    assert R["finishTwice"] == 2


def test_wiring_in_templates():
    g = (TPL / "game.html").read_text(encoding="utf-8")
    assert "return wrapUp()" in g and "Rest.due()" in g and "Stuck.after(qi,'skipped')" in g
    assert "teach_back:" in g and "my_question:" in g
    lz = (TPL / "lesson.html").read_text(encoding="utf-8")
    assert "DECK.preview?preview():map()" in lz and "preview_seconds:" in lz
    k = (TPL / "kit.js").read_text(encoding="utf-8")
    assert "Teach-back to a grown-up" in k and "Their own test question" in k


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
