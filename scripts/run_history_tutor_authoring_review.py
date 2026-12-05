"""Loopback-only reader for the 120-question history tutor authoring queue."""
from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "data/private/history-tutor-authoring-v1/review_queue.jsonl"
CROPS = ROOT / "data/private/ayt-history-exam/human-review-v1/crops"

HTML = r"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>120 soru · tarih öğretmeni yazım kuyruğu</title><style>
:root{font:16px/1.55 system-ui,sans-serif;color:#17252b;background:#f5f3ed}*{box-sizing:border-box}body{margin:0}header{background:#123a46;color:#fff;padding:1.1rem 1.5rem}.intro,.layout{max-width:1440px;margin:auto;padding:1.4rem 1.5rem}.notice{background:#fff8e9;border-left:5px solid #d89b28;padding:.8rem 1rem;border-radius:.35rem}.layout{display:grid;grid-template-columns:280px 1fr;gap:1rem}.panel{background:#fff;border:1px solid #d8dedc;border-radius:1rem;padding:1rem}.sidebar{position:sticky;top:1rem;align-self:start;max-height:calc(100vh - 2rem);overflow:auto}select,button{font:inherit}select,button{width:100%;padding:.6rem;border:1px solid #aab9b8;border-radius:.45rem;background:#fff}.list{list-style:none;padding:0;margin:1rem 0;display:grid;gap:.35rem}.list button{text-align:left;cursor:pointer}.list button[aria-current=true]{background:#e7f5f4;border-color:#0c6572}.list small{display:block;color:#4d6267}.pill{display:inline-block;background:#e8f2f3;color:#115266;border-radius:2rem;padding:.15rem .55rem;font-weight:700;font-size:.82rem}.question,.source{background:#f7f9f8;padding:1rem;border-radius:.65rem;margin:.8rem 0}.choices{padding-left:1.5rem}.quote{border-left:4px solid #9ebec0;padding:.5rem .8rem;white-space:pre-wrap}.crop{max-width:100%;border:1px solid #cbd6d4;margin-top:.5rem}.nav{display:flex;gap:.6rem;margin-top:1rem}.nav button{width:auto;cursor:pointer}@media(max-width:800px){.layout{display:block}.sidebar{position:static;max-height:none;margin-bottom:1rem}}</style></head><body>
<header><strong>ErişSTEM · Tarih öğretmeni</strong><span style="float:right">Yerel, salt okunur inceleme</span></header><section class="intro"><h1>120 soru gruplu yazım kuyruğu</h1><p class="notice">Burada henüz öğretmen cevabı yazılmadı. Her satır kaynak doğrulaması ve doğal öğrenci-öğretmen diyaloğu yazımı için hazırlanmış bir iş kartıdır. Kapalı test grupları görüntülenebilir fakat eğitim verisine dönüşmez.</p><p id="summary">Yükleniyor…</p></section><div class="layout"><aside class="panel sidebar"><label for="split">Ayrım</label><select id="split"><option value="all">Tüm 120 soru</option><option value="train">Eğitim adayları</option><option value="dev">Geliştirme adayları</option><option value="closed_test">Kapalı test</option></select><ol class="list" id="list"></ol></aside><main class="panel" id="content">Yükleniyor…</main></div><script>
const state={rows:[],selected:null};const $=id=>document.getElementById(id);const text={train:'Eğitim',dev:'Geliştirme',closed_test:'Kapalı test'};
function visible(){const f=$('split').value;return state.rows.filter(x=>f==='all'||x.planned_split===f)}
function renderList(){const rows=visible(),list=$('list');list.replaceChildren();for(const row of rows){const li=document.createElement('li'),b=document.createElement('button');b.textContent=row.question_group_id;b.setAttribute('aria-current',String(row.id===state.selected));const s=document.createElement('small');s.textContent=`${text[row.planned_split]} · ${row.source_validation.readiness_tier==='ai_prevalidated'?'ön doğrulamalı':row.source_validation.readiness_tier==='approved_source_pack'?'onaylı kaynak paketi':'ek kaynak incelemesi'}`;b.append(s);b.onclick=()=>{state.selected=row.id;render()};li.append(b);list.append(li)}const c={};for(const r of state.rows)c[r.planned_split]=(c[r.planned_split]||0)+1;$('summary').textContent=`${state.rows.length} bağımsız soru grubu · ${c.train||0} eğitim · ${c.dev||0} geliştirme · ${c.closed_test||0} kapalı test`}
function add(tag,value,parent,cls){const el=document.createElement(tag);if(value!==undefined)el.textContent=value;if(cls)el.className=cls;parent.append(el);return el}
function render(){renderList();const row=state.rows.find(x=>x.id===state.selected),c=$('content');c.replaceChildren();if(!row)return;add('span',`${row.question_group_id} · ${text[row.planned_split]}` ,c,'pill');add('h2','Öğrencinin gördüğü soru',c);const q=add('div',undefined,c,'question');add('p',row.student_visible.question,q);const ol=add('ol',undefined,q,'choices');ol.type='A';for(const choice of row.student_visible.choices)add('li',choice,ol);const card=row.student_visible.source_card;if(card.shown_with_question){add('h3','Öğrencinin soruyla birlikte gördüğü bilgi kutusu',q);add('p',card.reason,q);add('p',card.card.quote,q,'quote')}else add('p',card.reason,q);add('h2','Öğretmenin kaynak kanıtı',c);const src=add('div',undefined,c,'source');add('p',`${row.teacher_only_evidence.source_id} · s. ${row.teacher_only_evidence.page}`,src);add('p',row.teacher_only_evidence.quote,src,'quote');if(row.source_validation.crop){const image=document.createElement('img');image.className='crop';image.alt=`Kaynak kırpımı: ${row.question_group_id}`;image.src='/crop/'+encodeURIComponent(row.source_validation.crop.split('/').pop());src.append(image)}add('h2','Modelin öğreneceği diyaloglar',c);add('p','Bu soru için altı öğrenci durumu ve buna karşılık altı onaylı öğretmen yanıtı yazılacak:',c);const scenarios=add('ol',undefined,c);for(const item of row.authoring.required_dialogue_scenarios)add('li',item.replaceAll('_',' '),scenarios);add('h2','Yazım ve inceleme durumu',c);add('p',`Kaynak: ${row.source_validation.readiness_tier}. Sonraki işlem: ${row.source_validation.next_action}.`,c);add('p','Öğrenci senaryosu, konuşma geçmişi ve öğretmen hedefi henüz yazılmadı. Bu, otomatik taslakların eğitim verisi gibi görünmesini önlemek içindir.',c);const rows=visible(),i=rows.findIndex(x=>x.id===row.id),nav=add('div',undefined,c,'nav');for(const[d,label]of[[-1,'← Önceki'],[1,'Sonraki →']]){const b=add('button',label,nav);b.disabled=!rows[i+d];b.onclick=()=>{state.selected=rows[i+d].id;render()}}}
$('split').onchange=()=>{const rows=visible();state.selected=rows[0]?.id||null;render()};fetch('/api/items').then(r=>r.json()).then(rows=>{state.rows=rows;state.selected=rows[0].id;render()}).catch(e=>{$('content').textContent='Yüklenemedi: '+e.message});</script></body></html>"""


def load_rows() -> list[dict]:
    rows = [json.loads(line) for line in QUEUE.read_text(encoding="utf-8").splitlines() if line]
    if len(rows) < 120 or len({row["question_group_id"] for row in rows}) != len(rows):
        raise ValueError("en az 120 tekil soru grubu gerekli")
    if any(row["authoring"]["teacher_target"] is not None for row in rows):
        raise ValueError("Salt okunur kuyrukta öğretmen hedefi bulunmamalı")
    return rows


def main() -> None:
    global QUEUE
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8770)
    parser.add_argument("--queue", type=Path, default=QUEUE)
    args = parser.parse_args()
    QUEUE = args.queue.resolve()
    rows = load_rows()

    class Handler(BaseHTTPRequestHandler):
        def send(self, status: int, body: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            path = urlsplit(self.path).path
            if path == "/":
                self.send(200, HTML.encode(), "text/html; charset=utf-8")
            elif path == "/api/items":
                self.send(200, json.dumps(rows, ensure_ascii=False).encode(), "application/json; charset=utf-8")
            elif path.startswith("/crop/"):
                name = unquote(path.removeprefix("/crop/"))
                crop = (CROPS / name).resolve()
                if crop.is_file() and crop.is_relative_to(CROPS.resolve()):
                    self.send(200, crop.read_bytes(), "image/png")
                else:
                    self.send(404, b"not found", "text/plain")
            else:
                self.send(404, b"not found", "text/plain")

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"120 soruluk tarih ogretmeni incelemesi: http://127.0.0.1:{args.port}/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
