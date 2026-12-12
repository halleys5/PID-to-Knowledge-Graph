#!/usr/bin/env python3
"""Render extracted sheets as one self-contained HTML review page.

Every item is drawn where it was read on the drawing (its bbox), with process
lines, signal lines and QA flags. The original drawing can be laid underneath
or shown beside the redraw, so a reviewer can see misses at a glance.

Usage:
    python render_sheets_html.py WORK_DIR [--out FILE] [--no-drawing]
        [--drawing-width 2200]

WORK_DIR is the folder holding manifest.json and kg/graph.json.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import sys
from collections import defaultdict
from pathlib import Path

POSITIONED = {"Equipment", "Component", "Instrument", "OffPageConnector", "Boundary"}


def _prov_on(node: dict, sheet: str):
    for p in node.get("provenance") or []:
        if p.get("sheet") == sheet and p.get("bbox"):
            return p
    return None


def _render_page(pdf: str, page: int, width: int) -> str:
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(pdf)
    pg = doc[page - 1]
    w_pt, _ = pg.get_size()
    img = pg.render(scale=width / w_pt).to_pil().convert("L")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=62)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def build_data(work: Path, with_drawing: bool, width: int) -> dict:
    manifest = json.loads((work / "manifest.json").read_text())
    graph = json.loads((work / "kg" / "graph.json").read_text())
    nodes = {n["id"]: n for n in graph["nodes"]}
    page_info = {p["page"]: p for p in manifest.get("pages", [])}

    sheets = sorted(
        (n for n in graph["nodes"] if n["type"] == "Sheet"),
        key=lambda n: (n.get("attributes") or {}).get("page", 0),
    )
    issues_by_sheet = defaultdict(list)
    for i in graph.get("issues", []):
        issues_by_sheet[i.get("sheet")].append(i)

    out = []
    for s in sheets:
        sid = s["id"]
        attrs = s.get("attributes") or {}
        page = attrs.get("page")
        if page is None:
            pages = {p.get("page") for n in graph["nodes"] for p in n.get("provenance") or [] if p.get("sheet") == sid}
            page = min(x for x in pages if x) if pages else None
        info = page_info.get(page, {})
        aspect = (info.get("height_pt") or 1584) / (info.get("width_pt") or 2448)

        flagged = defaultdict(list)
        for i in issues_by_sheet.get(sid, []):
            if i.get("node"):
                flagged[i["node"]].append(f'{i["severity"]}: {i["message"]}')

        items, pos = [], set()
        for n in graph["nodes"]:
            if n["type"] not in POSITIONED:
                continue
            p = _prov_on(n, sid)
            if not p:
                continue
            a = n.get("attributes") or {}
            label = n.get("label") or n["id"]
            letters = a.get("isa_letters") or a.get("function") or ""
            number = label[len(letters):].lstrip("-") if letters and label.upper().startswith(letters) else ""
            items.append({
                "id": n["id"], "type": n["type"], "kind": n.get("kind"), "label": label,
                "name": n.get("name") or "", "letters": letters, "number": number,
                "location": a.get("location"), "bbox": p["bbox"],
                "conf": n.get("confidence", 1.0),
                "notes": a.get("notes") or n.get("notes") or "",
                "io": " ".join(x for x in (a.get("io_type"), a.get("io_location")) if x),
                "direction": a.get("direction"),
                "flags": flagged.get(n["id"], []),
                "local": p.get("local_id"),
            })
            pos.add(n["id"])

        edges = [e for e in graph["edges"] if e.get("sheet") == sid]
        succ = defaultdict(list)
        for e in edges:
            if e["type"] == "FLOWS_TO":
                succ[e["source"]].append(e)

        flows, seen = [], set()
        for start in pos:
            stack = [(e, e.get("confidence", 1), (e.get("attributes") or {}).get("flow_direction")) for e in succ[start]]
            visited = set()
            while stack:
                e, conf, fd = stack.pop()
                t = e["target"]
                if t in pos:
                    key = (start, t)
                    if key not in seen and t != start:
                        seen.add(key)
                        flows.append({"a": start, "b": t, "conf": conf, "dir": fd or "shown"})
                    continue
                if t in visited:
                    continue
                visited.add(t)
                for e2 in succ[t]:
                    fd2 = (e2.get("attributes") or {}).get("flow_direction")
                    stack.append((e2, min(conf, e2.get("confidence", 1)), "inferred" if "inferred" in (fd, fd2) else fd2 or fd))

        signals = [
            {"a": e["source"], "b": e["target"], "kind": (e.get("attributes") or {}).get("signal_type", "electrical"),
             "purpose": (e.get("attributes") or {}).get("purpose", ""), "conf": e.get("confidence", 1)}
            for e in edges if e["type"] == "SIGNAL_TO" and e["source"] in pos and e["target"] in pos
        ]
        measures = [{"a": e["source"], "b": e["target"]} for e in edges
                    if e["type"] == "MEASURES" and e["source"] in pos and e["target"] in pos]

        unpositioned = [
            {"id": i.get("node") or "", "msg": f'{i["severity"]}: {i["message"]}', "bbox": i.get("bbox")}
            for i in issues_by_sheet.get(sid, [])
        ]
        drawing = None
        if with_drawing and page and manifest.get("source_pdf") and Path(manifest["source_pdf"]).exists():
            drawing = _render_page(manifest["source_pdf"], page, width)
        out.append({
            "sheet": s.get("label") or sid, "title": attrs.get("title") or s.get("name") or "",
            "page": page, "aspect": aspect, "items": items, "flows": flows, "signals": signals,
            "measures": measures, "issues": unpositioned, "drawing": drawing,
        })
    return {"plant": manifest.get("plant_name") or "", "sheets": out,
            "generated": graph.get("generated_at"), "generator": graph.get("generator")}


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<meta name="claude:search" content="Review page for P&amp;ID sheets read into a process knowledge graph. Each extracted instrument, piece of equipment, pipe run and signal line is redrawn where it sits on the drawing, over or beside the original sheet, so missed or misplaced items stand out. Sheet tabs, overlay and side-by-side views, zoom and pan, click an item for its connections, QA flags listed per sheet.">
<style>
:root{--bg:#f6f5f2;--panel:#fff;--ink:#1d2327;--muted:#66707a;--line:#d9d6cf;--accent:#1f5fa8;
--proc:#1d2327;--sig:#1f5fa8;--soft:#7b4fb0;--meas:#8a8f96;--warn:#c4600a;--err:#c0262d;--equip:#e9f0f7;--hi:#f2c200}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#15181b;--panel:#1d2125;--ink:#e6e8ea;--muted:#9aa3ab;--line:#33393f;
--accent:#6fa8e8;--proc:#e6e8ea;--sig:#6fa8e8;--soft:#b48be0;--meas:#7d858d;--warn:#f0954a;--err:#ff6b6b;--equip:#22303d;--hi:#f2c200}}
:root[data-theme=dark]{--bg:#15181b;--panel:#1d2125;--ink:#e6e8ea;--muted:#9aa3ab;--line:#33393f;
--accent:#6fa8e8;--proc:#e6e8ea;--sig:#6fa8e8;--soft:#b48be0;--meas:#7d858d;--warn:#f0954a;--err:#ff6b6b;--equip:#22303d;--hi:#f2c200}
*{box-sizing:border-box}body{margin:0;font:14px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--bg);color:var(--ink);
height:100vh;display:flex;flex-direction:column}
header{display:flex;flex-wrap:wrap;gap:12px;align-items:center;padding:10px 16px;border-bottom:1px solid var(--line);background:var(--panel)}
h1{font-size:16px;margin:0 12px 0 0;font-weight:600}
.tabs button,.seg button{border:1px solid var(--line);background:transparent;color:var(--ink);padding:5px 10px;cursor:pointer;font:inherit}
.tabs button{border-radius:6px;margin-right:4px}.tabs button.on{background:var(--accent);color:#fff;border-color:var(--accent)}
.seg{display:inline-flex}.seg button{border-radius:0;margin-left:-1px}.seg button:first-child{border-radius:6px 0 0 6px}
.seg button:last-child{border-radius:0 6px 6px 0}.seg button.on{background:var(--ink);color:var(--bg)}
label.t{display:inline-flex;gap:4px;align-items:center;color:var(--muted);font-size:13px;cursor:pointer}
main{flex:1;display:flex;min-height:0}#stage{flex:1;display:flex;min-width:0;position:relative}
.pane{flex:1;position:relative;overflow:hidden;border-right:1px solid var(--line);background:var(--panel);touch-action:none}
.pane svg{width:100%;height:100%;display:block;cursor:grab}.pane .cap{position:absolute;left:8px;top:6px;font-size:12px;color:var(--muted);
background:var(--panel);padding:1px 6px;border-radius:4px;pointer-events:none}
aside{width:320px;overflow:auto;padding:12px 14px;background:var(--panel);border-left:1px solid var(--line)}
aside h2{font-size:13px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);margin:14px 0 6px}
.iss{font-size:12.5px;padding:6px 8px;border-left:3px solid var(--warn);margin:4px 0;background:var(--bg);cursor:pointer;border-radius:0 4px 4px 0}
.iss.e{border-color:var(--err)}.iss.i{border-color:var(--meas)}
#detail{font-size:13px}#detail .k{color:var(--muted)}#detail ul{padding-left:18px;margin:4px 0}
.legend{font-size:12px;color:var(--muted)}.legend svg{vertical-align:middle;margin-right:6px}
#tip{position:fixed;pointer-events:none;background:var(--ink);color:var(--bg);font-size:12px;padding:6px 8px;border-radius:6px;max-width:320px;display:none;z-index:9}
.lbl{fill:var(--ink)}.nm{fill:var(--muted)}
.item{cursor:pointer}.item:hover .shape,.item.sel .shape{stroke:var(--hi);stroke-width:2.2}
.dim{opacity:.15}
@media (max-width:820px){aside{display:none}}
</style></head><body>
<header><h1 id="h">__TITLE__</h1><div class="tabs" id="tabs"></div>
<div class="seg" id="mode"><button data-m="overlay" class="on">Overlay</button><button data-m="side">Side by side</button><button data-m="redraw">Redraw only</button></div>
<label class="t">Drawing <input type="range" id="op" min="0" max="100" value="35"></label>
<label class="t"><input type="checkbox" id="cP" checked>Process</label>
<label class="t"><input type="checkbox" id="cS" checked>Signals</label>
<label class="t"><input type="checkbox" id="cM">Measures</label>
<label class="t"><input type="checkbox" id="cN" checked>Names</label>
<button id="zi" style="border:1px solid var(--line);background:transparent;color:var(--ink);border-radius:6px;padding:5px 10px;cursor:pointer">+</button><button id="zo" style="border:1px solid var(--line);background:transparent;color:var(--ink);border-radius:6px;padding:5px 10px;cursor:pointer">−</button>
<button id="fit" style="border:1px solid var(--line);background:transparent;color:var(--ink);border-radius:6px;padding:5px 10px;cursor:pointer">Fit</button>
</header>
<main><div id="stage"></div><aside>
<div id="detail"><span class="k">Click an item to see its connections. Scroll to zoom, drag to pan.</span></div>
<h2>QA flags on this sheet</h2><div id="issues"></div>
<h2>Legend</h2><div class="legend" id="legend"></div>
<p class="legend" id="gen"></p>
</aside></main><div id="tip"></div>
<script>
const DATA=__DATA__;
const W=1000;let cur=0,mode='overlay',vb=null,sel=null;
const $=s=>document.querySelector(s),NS='http://www.w3.org/2000/svg';
function el(t,a,p){const e=document.createElementNS(NS,t);if(t==='text'&&a['font-size']==null)a['font-size']=a.class==='nm'?5.5:7;for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e}
function esc(s){return String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
const tabs=$('#tabs');DATA.sheets.forEach((s,i)=>{const b=document.createElement('button');b.textContent=s.sheet;b.title=s.title;b.onclick=()=>{cur=i;vb=null;sel=null;render()};tabs.appendChild(b)});
document.querySelectorAll('#mode button').forEach(b=>b.onclick=()=>{mode=b.dataset.m;render()});
['#op','#cP','#cS','#cM','#cN'].forEach(s=>$(s).oninput=()=>render());$('#fit').onclick=()=>{vb=null;render()};
const zb=f=>{if(!vb)return;const cx=vb[0]+vb[2]/2,cy=vb[1]+vb[3]/2;vb=[cx-vb[2]*f/2,cy-vb[3]*f/2,vb[2]*f,vb[3]*f];syncVB()};$('#zi').onclick=()=>zb(1/1.5);$('#zo').onclick=()=>zb(1.5);
function center(b){return[(b[0]+b[2])/2*W,(b[1]+b[3])/2*W*S().aspect]}
function S(){return DATA.sheets[cur]}
function confStroke(c){return c<0.7?'var(--warn)':null}
function drawSheet(svg,withDrawing,withRedraw){
  const s=S(),H=W*s.aspect,byId={};s.items.forEach(i=>byId[i.id]=i);
  if(!vb)vb=[0,0,W,H];svg.setAttribute('viewBox',vb.join(' '));
  el('rect',{x:0,y:0,width:W,height:H,fill:'var(--panel)'},svg);
  if(withDrawing&&s.drawing){const op=mode==='overlay'?$('#op').value/100:1;
    el('image',{href:s.drawing,x:0,y:0,width:W,height:H,opacity:op,preserveAspectRatio:'none'},svg);}
  if(!withRedraw)return;
  const g=el('g',{},svg);
  const linked=sel?new Set([sel,...s.signals.filter(x=>x.a===sel||x.b===sel).flatMap(x=>[x.a,x.b]),
     ...s.flows.filter(x=>x.a===sel||x.b===sel).flatMap(x=>[x.a,x.b]),...s.measures.filter(x=>x.a===sel||x.b===sel).flatMap(x=>[x.a,x.b])]):null;
  const dim=(a,b)=>linked&&!(linked.has(a)&&linked.has(b))?'dim':'';
  const defs=el('defs',{},g);
  [['ap','var(--proc)'],['as','var(--sig)'],['ao','var(--soft)']].forEach(([id,c])=>{const m=el('marker',{id,viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:5,markerHeight:5,orient:'auto-start-reverse'},defs);el('path',{d:'M0,0L10,5L0,10z',fill:c},m)});
  function edgePts(a,b){const A=center(byId[a].bbox),B=center(byId[b].bbox);const ra=rad(byId[a]),rb=rad(byId[b]);
    const dx=B[0]-A[0],dy=B[1]-A[1],L=Math.hypot(dx,dy)||1;return[A[0]+dx/L*ra,A[1]+dy/L*ra,B[0]-dx/L*rb,B[1]-dy/L*rb]}
  function rad(i){const b=i.bbox;if(i.type==='Instrument')return Math.max(6,Math.min((b[2]-b[0])*W,(b[3]-b[1])*W*S().aspect)/2*0.8);return 3}
  if($('#cM').checked)s.measures.forEach(m=>{const[x1,y1,x2,y2]=edgePts(m.a,m.b);el('line',{x1,y1,x2,y2,stroke:'var(--meas)','stroke-width':.6,'stroke-dasharray':'1 2',class:dim(m.a,m.b)},g)});
  if($('#cP').checked)s.flows.forEach(f=>{const[x1,y1,x2,y2]=edgePts(f.a,f.b);el('line',{x1,y1,x2,y2,stroke:confStroke(f.conf)||'var(--proc)','stroke-width':1.6,
    'stroke-dasharray':f.dir==='inferred'?'5 3':'','marker-end':'url(#ap)',class:dim(f.a,f.b)},g)});
  if($('#cS').checked)s.signals.forEach(x=>{const[x1,y1,x2,y2]=edgePts(x.a,x.b);const soft=x.kind==='software';
    el('line',{x1,y1,x2,y2,stroke:confStroke(x.conf)||(soft?'var(--soft)':'var(--sig)'),'stroke-width':1,'stroke-dasharray':soft?'1 2.5':'4 2',
    'stroke-linecap':'round','marker-end':soft?'url(#ao)':'url(#as)',class:dim(x.a,x.b)},g)});
  s.items.forEach(i=>{const b=i.bbox,x0=b[0]*W,y0=b[1]*H,w=(b[2]-b[0])*W,h=(b[3]-b[1])*H,[cx,cy]=center(b);
    const it=el('g',{class:'item'+(sel===i.id?' sel':'')+(linked&&!linked.has(i.id)?' dim':'')},g);
    const warn=i.flags.length?'var(--err)':confStroke(i.conf);
    if(i.type==='Instrument'){const r=rad(i);
      if(['scada','dcs','plc'].includes(i.location))el('rect',{x:cx-r,y:cy-r,width:2*r,height:2*r,fill:'none',stroke:'var(--ink)','stroke-width':.7},it);
      el('circle',{class:'shape',cx,cy,r,fill:'var(--panel)','fill-opacity':.85,stroke:warn||'var(--ink)','stroke-width':warn?1.6:.9},it);
      if(['dcs','plc','local_panel'].includes(i.location))el('line',{x1:cx-r,y1:cy,x2:cx+r,y2:cy,stroke:'var(--ink)','stroke-width':.6},it);
      const L=i.letters||'?',N=i.number||'—',f1=Math.min(r*.8,1.6*r/(L.length*.62)),f2=Math.min(r*.6,1.75*r/(N.length*.58));
      const t1=el('text',{x:cx,y:cy-r*.12,'text-anchor':'middle',class:'lbl','font-weight':600,'font-size':f1},it);t1.textContent=L;
      const t2=el('text',{x:cx,y:cy+r*.62,'text-anchor':'middle',class:'lbl','font-size':f2},it);t2.textContent=N;
      el('line',{x1:cx-r*.8,y1:cy+r*.08,x2:cx+r*.8,y2:cy+r*.08,stroke:'var(--muted)','stroke-width':.25},it);
      if($('#cN').checked&&i.name){const fs=Math.min(5.5,Math.max(1.8,2.6*r/(i.name.length*.56)));
        const n=el('text',{x:cx,y:cy-r-1.5,'text-anchor':'middle',class:'nm','font-size':fs},it);n.textContent=i.name}
    }else{const isOPC=i.type==='OffPageConnector',isB=i.type==='Boundary';
      const fill=i.type==='Equipment'?'var(--equip)':'var(--panel)';
      if(isOPC){const p=`M${x0},${y0}H${x0+w*.82}L${x0+w},${y0+h/2}L${x0+w*.82},${y0+h}H${x0}Z`;el('path',{class:'shape',d:p,fill,stroke:warn||'var(--ink)','stroke-width':.9},it)}
      else el('rect',{class:'shape',x:x0,y:y0,width:Math.max(w,4),height:Math.max(h,4),rx:isB?6:(i.type==='Component'?1:2),fill,'fill-opacity':i.type==='Equipment'?.55:.85,
        stroke:warn||'var(--ink)','stroke-width':warn?1.6:.8,'stroke-dasharray':isB?'3 2':''},it);
      if($('#cN').checked||i.type!=='Component'){const txt=i.type==='Component'?(i.kind||'').replace(/_/g,' '):(i.label||'');
        const room=Math.max(w*(isOPC?.8:.95),i.type==='Component'?18:10),fs=Math.min(i.type==='Component'?5:7,Math.max(1.8,room/(txt.length*.56)));
        const t=el('text',{x:isOPC?x0+w*.41:cx,y:i.type==='Equipment'?y0+fs+1.5:(i.type==='Component'?y0-1.5:cy+fs*.35),'text-anchor':'middle',
          class:i.type==='Component'?'nm':'lbl','font-size':fs},it);t.textContent=txt}}
    it.onmousemove=e=>{const tp=$('#tip');tp.style.display='block';tp.style.left=e.clientX+12+'px';tp.style.top=e.clientY+12+'px';
      tp.innerHTML=`<b>${esc(i.label)}</b> · ${esc(i.type)}${i.kind?' / '+esc(i.kind):''}<br>${i.name?esc(i.name)+'<br>':''}${i.location?'location: '+esc(i.location)+'<br>':''}${i.io?'I/O: '+esc(i.io)+'<br>':''}confidence ${i.conf}${i.flags.length?'<br>⚠ '+esc(i.flags[0]):''}`};
    it.onmouseleave=()=>$('#tip').style.display='none';
    it.onclick=e=>{e.stopPropagation();sel=sel===i.id?null:i.id;render()};
  });
}
function attachPanZoom(svg){const pts=new Map();let drag=null,pinch=null;
  const toVB=(x,y)=>{const r=svg.getBoundingClientRect();return[vb[0]+(x-r.left)/r.width*vb[2],vb[1]+(y-r.top)/r.height*vb[3]]};
  function zoomAt(x,y,f){const[mx,my]=toVB(x,y);vb=[mx-(mx-vb[0])*f,my-(my-vb[1])*f,vb[2]*f,vb[3]*f];syncVB()}
  svg.addEventListener('wheel',e=>{e.preventDefault();zoomAt(e.clientX,e.clientY,e.deltaY>0?1.15:1/1.15)},{passive:false});
  svg.addEventListener('pointerdown',e=>{pts.set(e.pointerId,[e.clientX,e.clientY]);svg.setPointerCapture(e.pointerId);
    if(pts.size===1)drag=[e.clientX,e.clientY,vb[0],vb[1]];
    else if(pts.size===2){const[p1,p2]=[...pts.values()];pinch=Math.hypot(p1[0]-p2[0],p1[1]-p2[1]);drag=null}});
  svg.addEventListener('pointermove',e=>{if(!pts.has(e.pointerId))return;pts.set(e.pointerId,[e.clientX,e.clientY]);
    if(pts.size===2&&pinch){const[p1,p2]=[...pts.values()],d=Math.hypot(p1[0]-p2[0],p1[1]-p2[1]);
      if(d>0){zoomAt((p1[0]+p2[0])/2,(p1[1]+p2[1])/2,pinch/d);pinch=d}}
    else if(drag){const r=svg.getBoundingClientRect();vb[0]=drag[2]-(e.clientX-drag[0])/r.width*vb[2];
      vb[1]=drag[3]-(e.clientY-drag[1])/r.height*vb[3];syncVB()}});
  const up=e=>{pts.delete(e.pointerId);if(pts.size<2)pinch=null;
    if(pts.size===1){const[q]=[...pts.values()];drag=[q[0],q[1],vb[0],vb[1]]}else if(!pts.size)drag=null};
  svg.addEventListener('pointerup',up);svg.addEventListener('pointercancel',up);
  svg.addEventListener('click',()=>{if(sel){sel=null;render()}})}
function syncVB(){document.querySelectorAll('.pane svg').forEach(s=>s.setAttribute('viewBox',vb.join(' ')))}
function zoomTo(b){const s=S(),H=W*s.aspect,pad=.06;vb=[(b[0]-pad)*W,(b[1]-pad)*H,(b[2]-b[0]+2*pad)*W,(b[3]-b[1]+2*pad)*H];render()}
function render(){const s=S();
  document.querySelectorAll('#tabs button').forEach((b,i)=>b.classList.toggle('on',i===cur));
  document.querySelectorAll('#mode button').forEach(b=>b.classList.toggle('on',b.dataset.m===mode));
  $('#h').textContent=`${DATA.plant} · ${s.sheet}${s.title?' — '+s.title:''}`;
  const st=$('#stage');st.innerHTML='';
  const panes=mode==='side'?[['Drawing',1,0],['Extraction redraw',0,1]]:mode==='overlay'?[['Redraw over drawing',1,1]]:[['Extraction redraw',0,1]];
  panes.forEach(([cap,d,r])=>{const p=document.createElement('div');p.className='pane';const svg=el('svg',{},p);
    const c=document.createElement('div');c.className='cap';c.textContent=cap;p.appendChild(c);st.appendChild(p);drawSheet(svg,d,r);attachPanZoom(svg)});
  const iss=$('#issues');iss.innerHTML=s.issues.length?'':'<span class="legend">None.</span>';
  s.issues.forEach(x=>{const d=document.createElement('div');d.className='iss'+(x.msg.startsWith('error')?' e':x.msg.startsWith('info')?' i':'');
    d.textContent=x.msg;if(x.bbox)d.onclick=()=>zoomTo(x.bbox);iss.appendChild(d)});
  const det=$('#detail');
  if(sel){const i=s.items.find(x=>x.id===sel),byId=Object.fromEntries(s.items.map(x=>[x.id,x])),nm=id=>esc(byId[id]?.label||id);
    const ins=s.signals.filter(x=>x.b===sel).map(x=>`<li>${nm(x.a)} → <span class="k">${esc(x.kind)} ${esc(x.purpose)}</span></li>`).join('');
    const outs=s.signals.filter(x=>x.a===sel).map(x=>`<li>→ ${nm(x.b)} <span class="k">${esc(x.kind)} ${esc(x.purpose)}</span></li>`).join('');
    const up=s.flows.filter(x=>x.b===sel).map(x=>`<li>${nm(x.a)}</li>`).join(''),dn=s.flows.filter(x=>x.a===sel).map(x=>`<li>${nm(x.b)}</li>`).join('');
    det.innerHTML=`<b>${esc(i.label)}</b><br><span class="k">${esc(i.type)}${i.kind?' / '+esc(i.kind):''} · id ${esc(i.local||i.id)} · conf ${i.conf}</span>
      ${i.name?'<br>'+esc(i.name):''}${i.io?'<br><span class="k">I/O</span> '+esc(i.io):''}${i.notes?'<br><span class="k">Note</span> '+esc(i.notes):''}
      ${i.flags.map(f=>'<div class="iss">'+esc(f)+'</div>').join('')}
      ${ins?'<br><span class="k">Signals in</span><ul>'+ins+'</ul>':''}${outs?'<span class="k">Signals out</span><ul>'+outs+'</ul>':''}
      ${up?'<span class="k">Flow from</span><ul>'+up+'</ul>':''}${dn?'<span class="k">Flow to</span><ul>'+dn+'</ul>':''}`;
  }else det.innerHTML='<span class="k">Click an item to see its connections. Scroll to zoom, drag to pan.</span>';
}
$('#legend').innerHTML=`
<div><svg width="34" height="10"><line x1="0" y1="5" x2="34" y2="5" stroke="var(--proc)" stroke-width="2"/></svg>process (dashed = direction inferred)</div>
<div><svg width="34" height="10"><line x1="0" y1="5" x2="34" y2="5" stroke="var(--sig)" stroke-dasharray="4 2"/></svg>electrical signal</div>
<div><svg width="34" height="10"><line x1="0" y1="5" x2="34" y2="5" stroke="var(--soft)" stroke-dasharray="1 2.5" stroke-linecap="round" stroke-width="1.5"/></svg>software link</div>
<div><svg width="34" height="10"><line x1="0" y1="5" x2="34" y2="5" stroke="var(--warn)" stroke-width="2"/></svg>confidence under 0.7</div>
<div><svg width="34" height="10"><line x1="0" y1="5" x2="34" y2="5" stroke="var(--err)" stroke-width="2"/></svg>QA flag on the item</div>
<div>Bubble: plain = field · in a square = SCADA/HMI · bar = panel/PLC/DCS</div>`;
$('#gen').textContent=`Generated from graph.json (${DATA.generated||''}). Redraw positions come from the extraction; anything never extracted will not appear here.`;
render();
</script></body></html>"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("work", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--no-drawing", action="store_true", help="leave the original drawing out of the page")
    ap.add_argument("--drawing-width", type=int, default=2200)
    a = ap.parse_args(argv)
    data = build_data(a.work, not a.no_drawing, a.drawing_width)
    if not data["sheets"]:
        print("error: no sheets in graph", file=sys.stderr)
        return 1
    title = f'{data["plant"]} - sheet review'
    html = TEMPLATE.replace("__TITLE__", title).replace("__DATA__", json.dumps(data, separators=(",", ":")).replace("</", "<\\/"))
    out = a.out or (a.work / "kg" / "sheet_review.html")
    out.write_text(html, encoding="utf-8")
    n = sum(len(s["items"]) for s in data["sheets"])
    print(f"wrote {out} ({out.stat().st_size // 1024} KB): {len(data['sheets'])} sheets, {n} items")
    return 0


if __name__ == "__main__":
    sys.exit(main())
