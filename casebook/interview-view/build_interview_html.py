"""Build interview-view HTML pages for one casebook.

Usage: python3 build_interview_html.py <case_dir>

<case_dir> holds walkthrough.md, deep-dives.md, quick-review.md (any subset) and
widgets.json. Each Markdown file may contain one or more blocks between
<!-- DIAGRAM:<key> START --> and <!-- DIAGRAM:<key> END -->; the block is replaced by
the interactive widget stored under widgets.json[<key>]. Widget types: flow,
sequence, flashcards. Output: <name>.html next to each Markdown file. Never
hand-edit the HTML; edit the Markdown or widgets.json and rebuild.
"""
import html as H
import json
import pathlib
import re
import sys

import markdown

SECTIONS = {
    "case-brief": "Case brief",
    "walkthrough": "Design walkthrough",
    "deep-dives": "Technical deep dives",
    "quick-review": "Quick review",
    "practice": "Practice",
}

CSS = r"""
:root{--bg:#0f1218;--panel:#171b23;--panel2:#1e2430;--text:#e6e9ef;--muted:#9aa3b2;--line:#2a3140;
--accent:#6aa9ff;--accent2:#8b7bff;--ok:#3ecf8e;--warn:#f5b84b;--bad:#ff6b6b}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 -apple-system,"Segoe UI",Inter,Roboto,sans-serif}
.layout{display:grid;grid-template-columns:270px 1fr;min-height:100vh}
nav{position:sticky;top:0;height:100vh;overflow:auto;background:var(--panel);border-right:1px solid var(--line);padding:22px 14px}
nav .brand{font-weight:700;font-size:15px;margin:0 8px 4px}nav .tag{color:var(--muted);font-size:12px;margin:0 8px 16px}
nav a{display:block;color:var(--muted);text-decoration:none;padding:7px 10px;border-radius:8px;font-size:14px}
nav a:hover,nav a.active{background:var(--panel2);color:var(--text)}nav a.active{box-shadow:inset 3px 0 0 var(--accent)}
main{max-width:1000px;padding:36px 44px 90px;width:100%}
h1{font-size:30px;line-height:1.25;margin:0 0 18px;background:linear-gradient(90deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;color:transparent}
h2{font-size:23px;margin:46px 0 14px;padding-top:14px;border-top:1px solid var(--line);scroll-margin-top:12px}
h3{font-size:17px;margin:28px 0 8px;color:var(--accent)}
p{margin:8px 0}ul,ol{margin:6px 0 12px;padding-left:22px}li{margin:4px 0}li::marker{color:var(--accent)}
strong{color:#fff}
code{background:var(--panel2);border:1px solid var(--line);padding:1px 6px;border-radius:5px;font-size:.9em;color:#ffd58a}
pre{background:#0b0e14;border:1px solid var(--line);border-radius:8px;padding:12px;overflow:auto}pre code{border:0;background:none;padding:0}
blockquote{margin:14px 0;padding:12px 16px;background:linear-gradient(90deg,rgba(106,169,255,.12),transparent);border-left:3px solid var(--accent);border-radius:0 10px 10px 0}
blockquote p{margin:2px 0}hr{display:none}
.tw{overflow-x:auto;margin:12px 0 16px;border:1px solid var(--line);border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:14px}th{background:var(--panel2);text-align:left;font-weight:600;color:#fff}
th,td{padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top}tr:last-child td{border-bottom:0}
tbody tr:hover{background:rgba(255,255,255,.025)}
li.chk{list-style:none;margin-left:-20px}li.chk::before{content:"\2610";color:var(--ok);margin-right:8px;font-size:17px}
.widget{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px;margin:20px 0}
.w-head strong{display:block;font-size:16px}.w-sub{color:var(--muted);font-size:13px}
.w-scen{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
.widget button{background:var(--panel2);color:var(--text);border:1px solid var(--line);border-radius:8px;padding:7px 12px;font-size:13px;cursor:pointer}
.widget button:hover{border-color:var(--accent)}.widget button.on{background:var(--accent);color:#0b0e14;border-color:var(--accent);font-weight:600}
.widget button.ok{border-color:rgba(62,207,142,.5)}.widget button.no{border-color:rgba(255,107,107,.45)}
.w-grid{display:grid;grid-auto-rows:minmax(58px,auto);gap:10px}
.node{display:flex;align-items:center;justify-content:center;text-align:center;font-size:12.5px;line-height:1.3;padding:8px;border-radius:10px;background:var(--panel2);border:1.5px solid var(--line);transition:all .3s}
.node.gate{border-style:dashed;border-color:var(--warn)}.node.outcome{border-radius:22px}.node.dim{opacity:.28}
.node.done{border-color:var(--ok);background:rgba(62,207,142,.12)}
.node.act{border-color:var(--accent);background:rgba(106,169,255,.22);box-shadow:0 0 0 4px rgba(106,169,255,.18);transform:scale(1.04);opacity:1}
.node.fail{border-color:var(--bad);background:rgba(255,107,107,.16);opacity:1}
.w-legend{display:flex;gap:16px;font-size:12px;color:var(--muted);margin:12px 0 4px}
.lg{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px;vertical-align:-1px;border:1.5px solid}
.lg.act{border-color:var(--accent);background:rgba(106,169,255,.3)}.lg.done{border-color:var(--ok);background:rgba(62,207,142,.2)}.lg.fail{border-color:var(--bad);background:rgba(255,107,107,.2)}
.w-ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:10px}.w-step{color:var(--muted);font-size:13px;margin-left:6px}
.w-note{margin-top:12px;padding:10px 12px;background:var(--panel2);border-radius:8px;font-size:14px;min-height:44px}
.w-outcome{margin-top:8px;padding:10px 12px;border-radius:8px;font-size:14px;background:rgba(62,207,142,.1);border:1px solid rgba(62,207,142,.35)}
.wlog{margin-top:12px;font:13px/1.5 ui-monospace,Menlo,monospace;background:#0b0e14;border:1px solid var(--line);border-radius:8px;padding:10px 12px;min-height:120px}
.wlog div{opacity:.55}.wlog div.cur{opacity:1;color:#fff}.wlog .bad{color:var(--bad)}.wlog .good{color:var(--ok)}
.fc{cursor:pointer;margin:14px 0 4px;min-height:170px;border-radius:14px;padding:22px 24px;background:linear-gradient(135deg,#1e2738,#1a1f2b);border:1.5px solid var(--line);display:flex;flex-direction:column;justify-content:center;transition:all .3s}
.fc.back{background:linear-gradient(135deg,#163028,#18241f);border-color:rgba(62,207,142,.5)}.fc.known{box-shadow:inset 4px 0 0 var(--ok)}
.fc-lab{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}.fc-txt{font-size:20px;line-height:1.45;margin:8px 0;color:#fff}
.fc-hint{font-size:12px;color:var(--muted)}.fc-tag{font-size:11px;color:var(--warn)}
.fc-bar{height:6px;background:var(--panel2);border-radius:4px;margin-top:12px;overflow:hidden}.fc-bar div{height:100%;width:0;background:var(--ok);transition:width .3s}
.topbtn{position:fixed;right:20px;bottom:20px;background:var(--accent);color:#0b0e14;border-radius:50%;width:42px;height:42px;display:flex;align-items:center;justify-content:center;text-decoration:none;font-weight:700}
@media (max-width:900px){.layout{grid-template-columns:1fr}nav{position:relative;height:auto}main{padding:24px 18px 80px}.w-grid{grid-template-columns:repeat(2,1fr)!important}.node{grid-area:auto!important}}
@media print{nav,.topbtn,.w-ctrl,.w-scen{display:none}.layout{display:block}body{background:#fff;color:#000}}
"""

# One runtime for every widget; each widget reads its JSON from a <script type="application/json">.
RUNTIME = r"""
(function(){
function el(t,c,h){const e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e;}
function controls(w,opts){const c=el("div","w-ctrl");const b={};
  opts.forEach(([k,l,cls])=>{b[k]=el("button",cls||"",l);c.appendChild(b[k]);});
  b.stat=el("span","w-step");c.appendChild(b.stat);w.appendChild(c);return b;}
function scenBar(w,names,pick){const s=el("div","w-scen");names.forEach(n=>{const x=el("button","",n);x.onclick=()=>pick(n);s.appendChild(x);});w.appendChild(s);
  return n=>[...s.children].forEach(x=>x.classList.toggle("on",x.textContent===n));}
function stepper(w,d,draw){
  const names=d.scenarios.map(s=>s.name),S={};d.scenarios.forEach(s=>S[s.name]=s);
  let cur=names[0],i=0,t=null;const mark=scenBar(w,names,n=>{cur=n;i=0;stop();render();});
  const area=draw.init(w);
  w.appendChild(el("div","w-legend",'<span><i class="lg act"></i>current</span><span><i class="lg done"></i>passed / safe</span><span><i class="lg fail"></i>failed / blocked</span>'));
  const b=controls(w,[["prev","&larr; Back"],["play","&#9654; Play"],["next","Next &rarr;"]]);
  const note=el("div",draw.noteClass);w.appendChild(note);const out=el("div","w-outcome");w.appendChild(out);
  function stop(){clearInterval(t);t=null;b.play.innerHTML="&#9654; Play";}
  function render(){mark(cur);const sc=S[cur];draw.paint(area,sc,i,note);b.stat.textContent=(i+1)+" / "+sc.steps.length;
    out.style.visibility=i===sc.steps.length-1?"visible":"hidden";out.innerHTML="<b>Outcome:</b> "+sc.outcome;}
  b.next.onclick=()=>{stop();if(i<S[cur].steps.length-1)i++;render();};
  b.prev.onclick=()=>{stop();if(i>0)i--;render();};
  b.play.onclick=()=>{if(t){stop();return;}if(i>=S[cur].steps.length-1)i=0;b.play.innerHTML="&#10074;&#10074; Pause";render();
    t=setInterval(()=>{if(i<S[cur].steps.length-1){i++;render();}else stop();},1700);};
  render();
}
const TYPES={
 flow(w,d){stepper(w,d,{noteClass:"w-note",
  init(w){const g=el("div","w-grid");g.style.gridTemplateColumns="repeat("+(d.cols||6)+",minmax(0,1fr))";const n={};
   d.nodes.forEach(x=>{const e=el("div","node "+(x.kind||"step"),x.label);e.style.gridRow=x.row;e.style.gridColumn=x.col+(x.span?" / span "+x.span:"");g.appendChild(e);n[x.id]=e;});
   w.appendChild(g);return n;},
  paint(n,sc,i,note){const fail=sc.fail||[],on=new Set(sc.steps.map(s=>s[0]));
   Object.entries(n).forEach(([k,e])=>{e.classList.remove("act","done","fail","dim");if(!on.has(k))e.classList.add("dim");});
   sc.steps.forEach((s,j)=>{const e=n[s[0]];if(!e)return;const f=fail.includes(s[0]);if(j<i)e.classList.add(f?"fail":"done");if(j===i)e.classList.add(f?"fail":"act");});
   note.innerHTML="<b>Step "+(i+1)+":</b> "+sc.steps[i][1];}});},
 sequence(w,d){stepper(w,d,{noteClass:"wlog",
  init(w){const g=el("div","w-grid");g.style.gridTemplateColumns="repeat("+d.actors.length+",minmax(0,1fr))";const n={};
   d.actors.forEach(x=>{const e=el("div","node "+(x.kind||"step"),x.label);g.appendChild(e);n[x.id]=e;});w.appendChild(g);return n;},
  paint(n,sc,i,log){const st=sc.steps[i];
   Object.entries(n).forEach(([k,e])=>{e.classList.remove("act","done","fail","dim");
     if(!st[0].includes(k))e.classList.add("dim");else e.classList.add(st[2]==="bad"?"fail":st[2]==="good"?"done":"act");});
   log.innerHTML=sc.steps.slice(0,i+1).map((s,j)=>'<div class="'+(j===i?"cur ":"")+(s[2]||"")+'">'+(j+1)+". "+s[1]+"</div>").join("");}});},
 flashcards(w,d){
  const Q=d.cards;let order=Q.map((_,k)=>k),i=0,fl=false;const known=new Set();
  const card=el("div","fc");const lab=el("div","fc-lab"),txt=el("div","fc-txt"),tag=el("div","fc-tag"),hint=el("div","fc-hint","Click the card or press Space to flip");
  [lab,txt,tag,hint].forEach(x=>card.appendChild(x));w.appendChild(card);
  const b=controls(w,[["prev","&larr; Prev"],["flip","Flip"],["next","Next &rarr;"],["shuf","Shuffle"],["got","Got it","ok"],["again","Review again","no"]]);
  const bar=el("div","fc-bar","<div></div>");w.appendChild(bar);
  function render(){const q=Q[order[i]];card.classList.toggle("back",fl);card.classList.toggle("known",known.has(order[i]));
   lab.textContent=fl?"Your answer":"Interviewer asks";txt.innerHTML=fl?q.a:q.q;tag.textContent=q.source==="added"?"Added card (not on the source page)":"";
   b.stat.textContent="Card "+(i+1)+" / "+Q.length+" · Known "+known.size;bar.firstChild.style.width=(known.size/Q.length*100)+"%";}
  function go(k){i=(i+k+Q.length)%Q.length;fl=false;render();}
  card.onclick=()=>{fl=!fl;render();};b.flip.onclick=card.onclick;b.next.onclick=()=>go(1);b.prev.onclick=()=>go(-1);
  b.shuf.onclick=()=>{order.sort(()=>Math.random()-.5);i=0;fl=false;render();};
  b.got.onclick=()=>{known.add(order[i]);go(1);};b.again.onclick=()=>{known.delete(order[i]);go(1);};
  document.addEventListener("keydown",e=>{const r=card.getBoundingClientRect();if(r.bottom<0||r.top>innerHeight)return;
   if(e.code==="Space"){e.preventDefault();card.onclick();}if(e.key==="ArrowRight")go(1);if(e.key==="ArrowLeft")go(-1);});
  render();}
};
document.querySelectorAll(".widget[data-key]").forEach(w=>{
  const d=JSON.parse(document.getElementById("wdata-"+w.dataset.key).textContent);
  w.appendChild(el("div","w-head","<strong>"+d.title+"</strong><span class=\"w-sub\">"+(d.subtitle||"")+"</span>"));
  TYPES[d.type](w,d);});
const links=[...document.querySelectorAll("nav a")];const secs=links.map(a=>document.getElementById(a.getAttribute("href").slice(1)));
addEventListener("scroll",()=>{let k=0;secs.forEach((s,j)=>{if(s&&s.getBoundingClientRect().top<120)k=j;});links.forEach((a,j)=>a.classList.toggle("active",j===k));});
})();
"""


def widget_html(key, data):
    payload = json.dumps(data).replace("</", "<\\/")
    return (f'<div class="widget" data-key="{key}"></div>'
            f'<script type="application/json" id="wdata-{key}">{payload}</script>')


def build(md_path, widgets):
    src = md_path.read_text()
    used = []

    def repl(m):
        used.append(m.group(1))
        return f"\n\nWIDGET_{m.group(1)}\n\n"

    body = re.sub(r"<!-- DIAGRAM:([\w-]+) START -->.*?<!-- DIAGRAM:\1 END -->", repl, src, flags=re.S)
    md = markdown.Markdown(extensions=["tables", "toc", "fenced_code", "sane_lists"])
    out = md.convert(body)
    for key in used:
        if key not in widgets:
            raise SystemExit(f"{md_path.name}: no widgets.json entry for '{key}'")
        out = out.replace(f"<p>WIDGET_{key}</p>", widget_html(key, widgets[key]))
    out = out.replace("<li>[ ] ", '<li class="chk">').replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    top = md.toc_tokens[0]
    title = H.escape(re.sub(r"<[^>]+>", "", top["name"]))
    toc = "".join(f'<a href="#{t["id"]}">{t["name"]}</a>' for t in top["children"])
    case = title.split(" — ")[0]
    sub = SECTIONS.get(md_path.stem, md_path.stem) + " · interview format"
    page = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>'
            f'<style>{CSS}</style></head><body><div class="layout">'
            f'<nav><div class="brand">{case}</div><div class="tag">{sub}</div>{toc}</nav>'
            f'<main>{out}</main></div><a class="topbtn" href="#" title="Back to top">&uarr;</a>'
            f'<script>{RUNTIME}</script></body></html>')
    target = md_path.with_suffix(".html")
    target.write_text(page)
    return target, used


def main():
    case_dir = pathlib.Path(sys.argv[1])
    wfile = case_dir / "widgets.json"
    widgets = json.loads(wfile.read_text()) if wfile.exists() else {}
    for name in SECTIONS:
        md_path = case_dir / f"{name}.md"
        if md_path.exists():
            target, used = build(md_path, widgets)
            print(f"built {target} widgets={used}")


if __name__ == "__main__":
    main()
