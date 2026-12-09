#!/usr/bin/env python3
"""Generate a static assignments page (one tab per student) from a CSV file.

The CSV has one row per batch, with the columns (in any order):
    Student, Batch, Done, Suggested deadline, Search prompt
Tabs appear in the order students first appear. "Done" counts as done when it holds
x, yes, true, 1 or done; leave it empty otherwise. Deadlines are dates as YYYY-MM-DD.

Usage:
    python make_page.py                          # data/assignments.csv -> index.html
    python make_page.py other.csv -o out.html    # any other input / output

Default paths are relative to this script, so it can be run from any folder.
Only the Python standard library is needed.
"""
import argparse
import csv
import datetime as dt
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SOURCE = HERE / "data" / "assignments.csv"
DEFAULT_OUTPUT = HERE / "index.html"

COLUMNS = ["Student", "Batch", "Done", "Suggested deadline", "Search prompt"]
DONE_WORDS = {"x", "yes", "true", "1", "done"}


def read_students(csv_path):
    students = {}  # name -> rows, in order of first appearance
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = set(COLUMNS) - set(reader.fieldnames or [])
        if missing:
            raise SystemExit(f"{csv_path}: missing column(s) {sorted(missing)}")
        for line, row in enumerate(reader, start=2):
            prompt = (row["Search prompt"] or "").strip()
            if not prompt:
                continue
            try:
                batch = int(row["Batch"])
            except ValueError:
                raise SystemExit(f"{csv_path}, line {line}: Batch is not a number: {row['Batch']!r}")
            students.setdefault(row["Student"].strip(), []).append({
                "b": batch,
                "d": (row["Suggested deadline"] or "").strip(),
                "done": (row["Done"] or "").strip().lower() in DONE_WORDS,
                "p": prompt,
            })
    return [{"name": name, "rows": rows} for name, rows in students.items()]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", nargs="?", default=DEFAULT_SOURCE, help="input CSV file (default: %(default)s)")
    parser.add_argument("-o", "--output", default=DEFAULT_OUTPUT, help="output HTML file (default: %(default)s)")
    args = parser.parse_args()

    students = read_students(args.source)
    data = json.dumps(students, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    today = dt.date.today()
    updated = f"{today.day} {today:%B %Y}"
    html = TEMPLATE.replace("__DATA__", data).replace("__UPDATED__", updated)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")

    for s in students:
        n_done = sum(r["done"] for r in s["rows"])
        print(f"{s['name']:>12}: {n_done}/{len(s['rows'])} done")
    print(f"Wrote {args.output}")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Search assignments</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Assistant:wght@400;600&family=Nunito:wght@700;800&display=swap" rel="stylesheet">
<style>
/* Netherlands eScience Center palette (esciencecenter.nl): violet #380339, blue #009ddd,
   light blue #e5f5fb, orange #ffb213; Nunito for headings, Assistant for text. */
:root{color-scheme:light dark;--violet:#380339;--blue:#009ddd;--sky:#e5f5fb;--orange:#ffb213;
--bg:light-dark(#fff,#170417);--ink:light-dark(#1d1d1b,#f2ecf2);--head:light-dark(var(--violet),#f2ecf2);
--mute:light-dark(#747474,#b9adb9);--line:light-dark(#e6e6e6,#3a1f3b);--chip:light-dark(var(--sky),#2a1230);
--link:light-dark(#00739f,#6cc9f0)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 Assistant,system-ui,sans-serif;overflow-x:clip}
button{font:inherit;color:inherit}
:focus-visible{outline:2px solid var(--blue);outline-offset:2px}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
header{background:var(--violet);color:#fff;padding:clamp(24px,4vw,44px) max(5vw,16px) 0}
.wrap{max-width:1040px;margin:0 auto}
h1{font:800 clamp(30px,4.6vw,44px)/1.05 Nunito,system-ui,sans-serif;margin:0 0 6px;text-wrap:balance}
.sub{color:#e5d9e6;margin:0 0 20px;font-size:16px}
nav{display:flex;gap:4px;overflow-x:auto}
nav button{border:0;background:transparent;color:#fff;padding:12px 20px;min-height:44px;border-radius:12px 12px 0 0;cursor:pointer;font:700 16px Nunito,system-ui,sans-serif;white-space:nowrap}
nav button:hover{background:rgb(255 255 255 / .1)}
nav button[aria-selected=true]{background:var(--bg);color:var(--head)}
nav small{font:400 14px Assistant,system-ui,sans-serif;opacity:.75;margin-left:6px}
main{padding:24px max(5vw,16px) 64px}
.prog{display:flex;align-items:center;gap:14px;margin-bottom:4px;flex-wrap:wrap}
.updated{color:var(--mute);font-size:14px;margin:0 0 18px}
.prog b{font:800 24px Nunito,system-ui,sans-serif;color:var(--head)}
.bar{flex:1 1 200px;height:10px;background:var(--chip);border-radius:5px;overflow:hidden}
.bar i{display:block;height:100%;background:var(--blue);width:0;transition:width .4s}
.row{display:grid;grid-template-columns:64px 250px 80px minmax(0,1fr) 140px;gap:14px;align-items:center;padding:12px 0;border-bottom:1px solid var(--line)}
.row.head{font-size:14px;color:var(--mute);padding-block:6px}
.num{font:800 18px Nunito,system-ui,sans-serif;color:var(--head);font-variant-numeric:tabular-nums}
.dl{white-space:nowrap;font-variant-numeric:tabular-nums}
.late{font-size:13px;font-weight:600;background:var(--orange);color:var(--violet);padding:1px 8px;border-radius:99px;margin-left:6px}
.pill{font-size:14px;padding:2px 12px;border-radius:99px;background:var(--chip);color:var(--head);white-space:nowrap;justify-self:start}
.pill.ok{background:light-dark(var(--violet),#6cc9f0);color:light-dark(#fff,var(--violet))}
.pr{font-size:15px;color:var(--mute)}
.pr strong{color:var(--ink);font-weight:600}
details summary{cursor:pointer;font-size:14px;color:var(--link);width:max-content}
details code{display:block;margin-top:6px;font-size:12px;overflow-wrap:anywhere;background:var(--chip);padding:8px;border-radius:8px;color:var(--ink)}
.cp{min-height:44px;border:2px solid var(--head);background:transparent;color:var(--head);border-radius:30px;font:700 15px Nunito,system-ui,sans-serif;cursor:pointer;padding:0 18px;white-space:nowrap}
.cp:hover{background:var(--violet);border-color:var(--violet);color:#fff}
.cp.copied{background:var(--blue);border-color:var(--blue);color:var(--violet)}
.row.isdone .num,.row.isdone .pr{opacity:.55}
footer{color:var(--mute);font-size:13px;margin-top:24px}
footer p{margin:0 0 4px}
@media(max-width:700px){
  .row.head{display:none}
  .row{grid-template-columns:auto 1fr auto;grid-template-areas:"n d s" "p p p" "c c c";gap:8px 12px}
  .num{grid-area:n}.dl{grid-area:d}.pill{grid-area:s}.pr{grid-area:p}.cp{grid-area:c;width:100%}
}
</style>
</head>
<body>
<header><div class="wrap">
  <h1>Search assignments</h1>
  <p class="sub">Five batches a week, no deadlines over the Christmas break (20 Dec – 3 Jan).</p>
  <nav id="tabs" role="tablist"></nav>
</div></header>
<main><div class="wrap">
  <div class="prog"><b id="count"></b><div class="bar"><i id="fill"></i></div></div>
  <p class="updated">Status last updated __UPDATED__.</p>
  <div class="row head"><span>Batch</span><span>Suggested deadline</span><span>Status</span><span>Search prompt</span><span></span></div>
  <div id="list"></div>
  <footer><p>by Pablo Rodríguez-Sánchez, Netherlands eScience Center, Amsterdam, 2026</p></footer>
</div></main>
<script>
{
const DATA=__DATA__;
const $=s=>document.querySelector(s);
const esc=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const slug=n=>n.toLowerCase().replace(/[^a-z0-9]+/g,'-');
const pad=n=>String(n).padStart(2,'0');
const t=new Date(),TODAY=`${t.getFullYear()}-${pad(t.getMonth()+1)}-${pad(t.getDate())}`;
const fmt=d=>{const[y,m,dd]=d.split('-').map(Number);return y?new Date(y,m-1,dd).toLocaleDateString('en-GB',{weekday:'short',day:'numeric',month:'short',year:'numeric'}):''};
const summary=p=>{const ids=p.replace(/^priref:/,'').split(' ')[0].split(',');return `<strong>${esc(ids[0])} – ${esc(ids[ids.length-1])}</strong> · ${ids.length} records`};
let cur=0;

function render(){
  const s=DATA[cur],n=s.rows.filter(r=>r.done).length;
  $('#tabs').innerHTML=DATA.map((x,i)=>`<button role="tab" aria-selected="${i===cur}" data-i="${i}">${esc(x.name)}<small>${x.rows.filter(r=>r.done).length}/${x.rows.length}</small></button>`).join('');
  $('#count').textContent=`${n} of ${s.rows.length} done`;
  $('#fill').style.width=(100*n/s.rows.length)+'%';
  $('#list').innerHTML=s.rows.map(r=>{
    const late=!r.done&&r.d&&r.d<TODAY;
    return `<div class="row ${r.done?'isdone':''}"><span class="num">${r.b}</span>
      <span class="dl">${esc(fmt(r.d))}${late?'<span class="late">overdue</span>':''}</span>
      <span class="pill ${r.done?'ok':''}">${r.done?'Done':'To do'}</span>
      <div class="pr">${summary(r.p)}<details><summary>Show full prompt</summary><code>${esc(r.p)}</code></details></div>
      <button class="cp" data-b="${r.b}">Copy prompt</button></div>`}).join('');
}
function pick(i){cur=i;const h='#'+slug(DATA[i].name);if(location.hash!==h)history.replaceState(null,'',h);render()}
function fromHash(){const i=DATA.findIndex(s=>slug(s.name)===location.hash.slice(1));pick(i<0?0:i)}

async function copy(btn,text){
  try{await navigator.clipboard.writeText(text)}catch(e){
    const ta=document.createElement('textarea');ta.value=text;document.body.appendChild(ta);ta.select();
    let ok=false;try{ok=document.execCommand('copy')}catch(_){}ta.remove();
    if(!ok){btn.textContent='Select ↑';btn.closest('.row').querySelector('details').open=true;return}
  }
  btn.textContent='Copied';btn.classList.add('copied');
  setTimeout(()=>{btn.textContent='Copy prompt';btn.classList.remove('copied')},1600);
}
$('#tabs').addEventListener('click',e=>{const b=e.target.closest('button');if(b)pick(+b.dataset.i)});
$('#list').addEventListener('click',e=>{const b=e.target.closest('.cp');if(!b)return;
  const r=DATA[cur].rows.find(x=>x.b===+b.dataset.b);if(r)copy(b,r.p)});
addEventListener('hashchange',fromHash);
fromHash();
}
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
