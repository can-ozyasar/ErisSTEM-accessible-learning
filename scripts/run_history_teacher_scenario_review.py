"""Local review screen for human evaluation of history-tutor scenarios."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "data/private/history-tutor-scenario-calibration-v1/items.jsonl"
HTML = """<!doctype html><html lang='tr'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Tarih öğretmeni senaryo incelemesi</title><style>:root{font:17px/1.6 system-ui,sans-serif;color:#17252b;background:#f5f3ed}body{margin:0}header{background:#123a46;color:white;padding:1rem 6vw}main{max-width:1020px;margin:auto;padding:1.5rem}.notice,.card,.qgroup{background:white;border-radius:12px;padding:1rem 1.2rem;margin:1rem 0;border:1px solid #d8dedc}.notice{border-left:5px solid #d89b28}h1{line-height:1.15}.tag{display:inline-block;background:#e7f5f4;color:#075a71;border-radius:99px;padding:.15rem .65rem;font-size:.82rem;font-weight:700;margin-right:.35rem}.tag-direct{background:#eaf4ea;color:#1d6636}.tag-split{background:#f0eff7;color:#4a3f82}.tag-approved{background:#d9f3e7;color:#115d3e}.tag-revise{background:#fdebd0;color:#8e5008}.tag-rejected{background:#fadbd8;color:#78281f}.tag-warn{background:#fff3cd;color:#856404}.q{background:#f7f9f8;padding:.8rem;border-radius:8px;white-space:pre-wrap}.choices{margin:.6rem 0 0;padding-left:1.3rem;color:#273b40}.choices li{margin:.15rem 0}.turn{padding:.7rem .9rem;margin:.5rem 0;border-radius:8px}.student{background:#fff8e9;border-left:4px solid #dca64d}.teacher{background:#e7f5f4;border-left:4px solid #0b665d}.meta{font-size:.9rem;color:#4d6267}.source{color:#4d6267;font-size:.92rem;margin:.4rem 0;padding:.4rem .6rem;background:#fafaf7;border-radius:6px}.filters,.actions{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;margin:.8rem 0}.filters select,.filters input{padding:.45rem .6rem;border:1px solid #aab9b8;border-radius:7px;font:inherit;background:white;width:auto}button,input,textarea{font:inherit}button{padding:.45rem .8rem;border:1px solid #0c6572;border-radius:7px;background:white;color:#075a71;cursor:pointer}button.btn-ok{border-color:#116e4a;color:#116e4a}button.btn-warn{border-color:#a65e0b;color:#8e5008}button.btn-bad{border-color:#922b21;color:#922b21}input,textarea{width:100%;padding:.55rem;border:1px solid #aab9b8;border-radius:7px;box-sizing:border-box}textarea{min-height:70px}.review{margin-top:1rem;border-top:1px solid #d8dedc;padding-top:.8rem}.ok{color:#176650;font-weight:700;margin-left:.6rem}.qhead{cursor:pointer;list-style:none;display:flex;flex-direction:column;gap:.35rem}.qhead::-webkit-details-marker{display:none}.qstem-preview{font-weight:600;color:#17252b}.qbody{margin-top:.8rem;border-top:1px solid #e6ecea;padding-top:.5rem}</style><header><strong>ErişSTEM · Tarih öğretmeni</strong></header><main><h1>Öğrenci–öğretmen senaryo incelemesi (120 Soru · 720 Diyalog)</h1><p class='notice'>Her kartı <strong>Onayla</strong>, <strong>Revizyon İste</strong> veya <strong>Çıkar</strong> olarak işaretleyebilirsiniz. Eğitim paketi <code>--approval-mode require-approved</code> ile açıldığında yalnızca onaylanan diyaloglar eğitime alınır.</p><label>İnceleyen adı<input id='reviewer' placeholder='Adınız (ör. can)'></label><div class='filters'><label>Soru <select id='qfilter'><option value='all'>Tüm sorular (120)</option></select></label><label>Akış <select id='mfilter'><option value='all'>Tüm akışlar</option><option value='guided_retry'>guided_retry (çözüm kapalı)</option><option value='direct_explanation'>direct_explanation (çözüm açık)</option></select></label><label>Durum <select id='sitfilter'><option value='all'>Tüm durumlar</option></select></label><label>Split <select id='spfilter'><option value='all'>Tüm splitler</option><option value='train'>train</option><option value='dev'>dev</option><option value='closed_test'>closed_test</option></select></label><label>İnceleme <select id='stfilter'><option value='all'>Tüm kararlar</option><option value='pending'>Bekleyen (onaysız)</option><option value='approved'>Onaylı</option><option value='needs_revision'>Revizyon gerekli</option><option value='rejected'>Çıkarılan</option><option value='style_warn'>Üslup/Emir uyarılılar</option></select></label><label>Ara <input id='search' placeholder='Soru, kavram veya diyalog ara...'></label><button id='expandAll' type='button'>Tümünü Aç</button><button id='collapseAll' type='button'>Tümünü Kapat</button></div><p id='summary' class='meta'></p><div id='app'></div></main><script>
const SITUATION_LABELS={kavrami_bilmeme:'Kavramı bilmeme',kavram_karistirma:'Kavram karıştırma',kismen_dogru_cikarim:'Kısmen doğru çıkarım',siklar_arasinda_kalma:'Şıklar arasında kalma',yanlis_gerekce:'Yanlış gerekçe',cozum_toparlama:'Çözümü toparlama'};
const STYLE_WARN_RE=/\\b(?:doğru\\s+(?:seçeneği|şıkkı)|seçeneği|şıkkı)\\s+işaretle(?:yebilirsin)?\\b|\\bişaretle\\.|(?:kademeleri\\s+eleyerek|basamağa\\s+ulaştın|mantık\\s+ve\\s+tarih\\s+bilgisiyle|tüm\\s+çeldiricileri.*temizledin|hiç\\s+karıştırmazsın)/i;
const STATUS_LABELS={approved:['Onaylı','tag-approved'],needs_revision:['Revizyon','tag-revise'],rejected:['Çıkarıldı','tag-rejected']};
Promise.all([fetch('/api/items').then(r=>r.json()),fetch('/api/reviews').then(r=>r.json())]).then(([rows,reviews])=>{
  const app=document.querySelector('#app'),qf=document.querySelector('#qfilter'),mf=document.querySelector('#mfilter'),sitf=document.querySelector('#sitfilter'),spf=document.querySelector('#spfilter'),stf=document.querySelector('#stfilter'),srch=document.querySelector('#search'),sum=document.querySelector('#summary');
  const groups=[...new Set(rows.map(r=>r.question_group_id))];
  const byQ=new Map();
  rows.forEach(r=>{if(!byQ.has(r.question_group_id))byQ.set(r.question_group_id,[]);byQ.get(r.question_group_id).push(r)});
  groups.forEach((g,idx)=>{const o=document.createElement('option');o.value=g;const stem=(byQ.get(g)[0].student_visible?.question||'').replace(/\\s+/g,' ').slice(0,55);o.textContent=`Soru ${idx+1} · ${stem}...`;qf.append(o)});
  Object.entries(SITUATION_LABELS).forEach(([k,v])=>{const o=document.createElement('option');o.value=k;o.textContent=v;sitf.append(o)});
  const addTurn=(node,role,content)=>{const d=document.createElement('div');d.className='turn '+(role==='user'?'student':'teacher');d.textContent=(role==='user'?'Öğrenci: ':'Öğretmen: ')+content;node.append(d)};
  const saveReviews=async(items)=>{
    const r=await fetch('/api/reviews',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({items})});
    const b=await r.json();
    if(!r.ok)throw new Error(b.error||'Kaydedilemedi');
    items.forEach(it=>{reviews[it.id]={reviewer:it.reviewer,status:it.status,comment:it.comment||''}});
  };
  let openSet=new Set([groups[0],groups[1],groups[2]]);
  const buildCard=(x)=>{
    const old=reviews[x.id]||{},c=document.createElement('article');
    c.className='card';
    const sit=SITUATION_LABELS[x.scenario_situation]||x.scenario_situation||'genel';
    const warn=STYLE_WARN_RE.test(x.teacher_target||'');
    const stInfo=old.status&&STATUS_LABELS[old.status]?`<span class='tag ${STATUS_LABELS[old.status][1]}'>${STATUS_LABELS[old.status][0]}</span>`:`<span class='tag'>Onay bekliyor</span>`;
    c.innerHTML=`<div><span class='tag ${x.response_mode==='direct_explanation'?'tag-direct':''}'>${sit}</span>${stInfo}${warn?`<span class='tag tag-warn'>Kalıp/Emir Uyarısı</span>`:''}</div><p class='meta'>Akış: <strong>${x.response_mode||'belirtilmemiş'}</strong> · Çözüm görünür: ${x.answer_visible?'evet':'hayır'} · Kelime: ${(x.teacher_target||'').trim().split(/\\s+/).length}</p><h2>Soru</h2><div class='q'></div><ol class='choices' type='A'></ol><section class='history'></section><h2>Öğrencinin son iletisi</h2><div class='turn student last-student'></div><h2>Öğretmenin yanıtı</h2><div class='turn teacher target'></div><details><summary>Kaynak dayanağı (${(x.teacher_only_evidence||[]).length})</summary><div class='sources'></div></details><div class='review'><label>Not (revizyon/çıkarma için önerilir)<textarea placeholder='Örnek: İfade doğal değil veya öğrenci cümlesine daha iyi bağlanmalı.'></textarea></label><div class='actions'><button type='button' class='btn-ok' data-st='approved'>Onayla</button><button type='button' class='btn-warn' data-st='needs_revision'>Revizyon İste</button><button type='button' class='btn-bad' data-st='rejected'>Çıkar</button><span class='ok'></span></div></div>`;
    c.querySelector('.q').textContent=x.student_visible.question;
    const cl=c.querySelector('.choices');(x.student_visible.choices||[]).forEach(ch=>{const li=document.createElement('li');li.textContent=ch;cl.append(li)});
    if(x.history?.length){const h=c.querySelector('.history');h.innerHTML='<h2>Önceki konuşma</h2>';x.history.forEach(t=>addTurn(h,t.role,t.content))}
    c.querySelector('.last-student').textContent='Öğrenci: '+x.learner_message;
    c.querySelector('.target').textContent='Öğretmen: '+x.teacher_target;
    const srcBox=c.querySelector('.sources');
    (x.teacher_only_evidence||[]).forEach(ev=>{const p=document.createElement('p');p.className='source';p.textContent=`[${ev.source_id||'kaynak'} · s.${ev.page??'?'}] ${ev.quote}`;srcBox.append(p)});
    const area=c.querySelector('textarea');area.value=old.comment||'';
    c.querySelectorAll('button[data-st]').forEach(btn=>{
      btn.onclick=async()=>{
        const reviewer=document.querySelector('#reviewer').value.trim()||'inceleyen';
        const status=btn.getAttribute('data-st');
        const comment=area.value.trim();
        if((status==='needs_revision'||status==='rejected')&&!comment){alert('Revizyon veya çıkarma kararı için kısa neden yazın.');return}
        try{
          await saveReviews([{id:x.id,reviewer,status,comment}]);
          c.querySelector('.ok').textContent=STATUS_LABELS[status][0]+' olarak kaydedildi.';
          updateSummary();
        }catch(e){alert(e.message)}
      };
    });
    return c;
  };
  let lastFilteredCount=rows.length,lastGroupCount=groups.length;
  const updateSummary=()=>{
    const vals=Object.values(reviews);
    const appCnt=vals.filter(v=>v.status==='approved').length;
    const revCnt=vals.filter(v=>v.status==='needs_revision').length;
    const rejCnt=vals.filter(v=>v.status==='rejected').length;
    sum.textContent=`Gösterilen: ${lastGroupCount}/${groups.length} soru (${lastFilteredCount}/${rows.length} kart) · Onaylı: ${appCnt} · Revizyon: ${revCnt} · Çıkarılan: ${rejCnt}`;
  };
  const render=()=>{
    app.innerHTML='';
    const qtext=srch.value.trim().toLowerCase();
    const filtered=rows.filter(x=>{
      const revSt=(reviews[x.id]?.status)||'pending';
      if(qf.value!=='all'&&x.question_group_id!==qf.value)return false;
      if(mf.value!=='all'&&x.response_mode!==mf.value)return false;
      if(sitf.value!=='all'&&x.scenario_situation!==sitf.value)return false;
      if(spf.value!=='all'&&(x.split||'')!==spf.value)return false;
      if(stf.value==='style_warn'&&!STYLE_WARN_RE.test(x.teacher_target||''))return false;
      if(stf.value!=='all'&&stf.value!=='style_warn'&&revSt!==stf.value)return false;
      if(qtext){const hay=[x.question_group_id,x.student_visible?.question,x.learner_message,x.teacher_target,...(x.history||[]).map(t=>t.content)].join(' ').toLowerCase();if(!hay.includes(qtext))return false}
      return true;
    });
    const fByQ=new Map();
    filtered.forEach(x=>{if(!fByQ.has(x.question_group_id))fByQ.set(x.question_group_id,[]);fByQ.get(x.question_group_id).push(x)});
    lastFilteredCount=filtered.length;lastGroupCount=fByQ.size;
    updateSummary();
    const forceOpen=qf.value!=='all'||Boolean(qtext);
    fByQ.forEach((cards,qid)=>{
      const qNo=groups.indexOf(qid)+1,sample=cards[0];
      const d=document.createElement('details');d.className='qgroup';
      if(forceOpen||openSet.has(qid))d.open=true;
      const appDone=cards.filter(x=>reviews[x.id]?.status==='approved').length;
      const sumEl=document.createElement('summary');sumEl.className='qhead';
      const stem=(sample.student_visible?.question||'').replace(/\\s+/g,' ');
      sumEl.innerHTML=`<div><span class='tag'>Soru ${qNo} / ${groups.length}</span><span class='tag'>${(sample.question_form||'').replaceAll('_',' ')}</span><span class='tag'>${cards.length} senaryo · Onay ${appDone}/${cards.length}</span>${sample.split?`<span class='tag tag-split'>${sample.split}</span>`:''}<span class='meta'>${qid} · ${sample.question_origin||''}</span></div><div class='qstem-preview'></div>`;
      sumEl.querySelector('.qstem-preview').textContent=stem.length>180?stem.slice(0,180)+'...':stem;
      const body=document.createElement('div');body.className='qbody';
      let renderedBody=false;
      const fill=()=>{
        if(renderedBody)return;
        renderedBody=true;
        const bar=document.createElement('div');bar.className='actions';
        const bulk=document.createElement('button');bulk.type='button';bulk.className='btn-ok';bulk.textContent=`Bu Sorunun ${cards.length} Kartını Onayla`;
        bulk.onclick=async()=>{
          const reviewer=document.querySelector('#reviewer').value.trim()||'inceleyen';
          await saveReviews(cards.map(it=>({id:it.id,reviewer,status:'approved',comment:reviews[it.id]?.comment||''})));
          render();
        };
        bar.append(bulk);body.append(bar);
        cards.forEach(x=>body.append(buildCard(x)));
      };
      if(d.open)fill();
      d.ontoggle=()=>{if(d.open){openSet.add(qid);fill()}else{openSet.delete(qid)}};
      d.append(sumEl,body);
      app.append(d);
    });
  };
  document.querySelector('#expandAll').onclick=()=>{groups.forEach(g=>openSet.add(g));render()};
  document.querySelector('#collapseAll').onclick=()=>{openSet.clear();render()};
  qf.onchange=render;mf.onchange=render;sitf.onchange=render;spf.onchange=render;stf.onchange=render;srch.oninput=render;
  render();
});
</script></html>"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8773)
    parser.add_argument("--items", type=Path, default=DEFAULT)
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.items.read_text(encoding="utf-8").splitlines() if line.strip()]
    reviews_path = args.items.parent / "reviews.json"

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            if self.path == "/":
                body, kind = HTML.encode("utf-8"), "text/html; charset=utf-8"
            elif self.path == "/api/items":
                body, kind = json.dumps(rows, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8"
            elif self.path == "/api/reviews":
                body, kind = (reviews_path.read_bytes() if reviews_path.exists() else b"{}"), "application/json; charset=utf-8"
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self) -> None:  # noqa: N802
            if self.path != "/api/reviews":
                self.send_error(404)
                return
            try:
                payload = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
                valid_ids = {row["id"] for row in rows}
                valid_statuses = {"approved", "needs_revision", "rejected"}
                batch = payload.get("items") if isinstance(payload.get("items"), list) else [payload]
                assert batch
                reviews = json.loads(reviews_path.read_text(encoding="utf-8")) if reviews_path.exists() else {}
                for entry in batch:
                    item_id = entry.get("id")
                    reviewer = str(entry.get("reviewer") or "").strip()
                    status = str(entry.get("status") or "approved").strip()
                    comment = str(entry.get("comment") or "").strip()
                    assert item_id in valid_ids
                    assert reviewer
                    assert status in valid_statuses
                    if status in {"needs_revision", "rejected"}:
                        assert comment
                    reviews[item_id] = {
                        "reviewer": reviewer,
                        "status": status,
                        "comment": comment,
                        "reviewed_at_utc": datetime.now(timezone.utc).isoformat(),
                    }
                reviews_path.write_text(json.dumps(reviews, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                data = b'{"ok":true}'
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            except Exception:
                self.send_error(400, "Geçersiz yorum")

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Senaryo incelemesi: http://{args.host}:{args.port}/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
