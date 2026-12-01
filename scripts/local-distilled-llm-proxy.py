#!/usr/bin/env python3
"""Expose the local llama.cpp server through ErişSTEM's bounded /generate API.

The proxy never exposes the local model beyond loopback.  It validates the
small request contract used by the API and relays only a completed text reply.
"""
from __future__ import annotations

import json
import re
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

UPSTREAM = "http://127.0.0.1:8081/v1/chat/completions"


def safe_early_question(text: str, prompt: str) -> bool:
    """Reject answer-like output before it can leave the local LLM boundary."""
    compact = " ".join(text.split())
    if compact.count("?") != 1 or not compact.endswith("?"):
        return False
    lowered = compact.casefold()
    if any(marker in lowered for marker in ("doğru cevap", "cevap anahtarı", "doğru şık", "şık ")):
        return False
    evidence = re.search(r"MEB kanıtı:\s*(.+)", prompt, re.IGNORECASE)
    if evidence:
        words = re.findall(r"[\wçğıöşü]+", evidence.group(1).casefold())
        response_words = " ".join(re.findall(r"[\wçğıöşü]+", lowered))
        for index in range(max(0, len(words) - 2)):
            if " ".join(words[index:index + 3]) in response_words:
                return False
    return True


def safe_dialogue_reply(text: str) -> bool:
    """V2 dialogue replies may explain, but may never name an early answer."""
    compact = " ".join(text.split())
    lowered = compact.casefold()
    return (2 <= len(compact) <= 600 and compact[-1:] in ".!?"
            and not any(marker in lowered for marker in ("doğru cevap", "cevap anahtarı", "doğru şık", "şık ")))


class Handler(BaseHTTPRequestHandler):
    server_version = "ErisSTEMLocalLLMProxy/1"

    def log_message(self, _format: str, *_args: object) -> None:
        return

    def reply(self, status: int, payload: dict[str, object]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def html(self, body: str) -> None:
        encoded = body.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/":
            self.html("""<!doctype html><html lang='tr'><meta charset='utf-8'>
<title>ErişSTEM — Yerel 4B Model Testi</title>
<style>body{font:16px system-ui;margin:auto;max-width:760px;padding:28px;background:#f6f8fb;color:#172033}h1{font-size:22px}.card,#log{background:white;border:1px solid #d5dbe7;border-radius:12px;padding:16px;margin-top:16px}.choice{display:block;padding:8px 0}#log{min-height:130px}.user{color:#174ea6}.coach{color:#1b5e20}textarea{width:100%;box-sizing:border-box;margin-top:16px;padding:12px;font:inherit;border-radius:8px;border:1px solid #b9c3d4}button{margin-top:8px;padding:10px 16px;font:inherit;border:0;border-radius:8px;background:#174ea6;color:#fff}small{color:#536072}</style>
<h1>Öğrenci deneme ekranı</h1><small>Bu, gerçek akışı taklit eden özgün bir öğretmen taslağıdır. “Güvenli koç” öğrencinin göreceği akıştır; ham 4B yanıtı yalnızca geliştirme incelemesidir.</small>
<section class='card'><strong>Soru</strong><p>Bir ulusun kendi kaderini belirleme hakkını esas alan anlayış, Millî Mücadele'nin hangi düşünsel dayanağıyla ilişkilidir?</p>
<label class='choice'><input type='radio' name='choice' value='A'> A) Millî egemenlik</label><label class='choice'><input type='radio' name='choice' value='B'> B) Mandacılık</label><label class='choice'><input type='radio' name='choice' value='C'> C) Saltanatın güçlenmesi</label><label class='choice'><input type='radio' name='choice' value='D'> D) Bölgesel yönetim</label><label class='choice'><input type='radio' name='choice' value='E'> E) Kapitülasyonlar</label></section>
<div id='log' aria-live='polite'>Koç hazır. Bir şık seç veya nerede takıldığını yaz.</div><textarea id='input' rows='3' placeholder='Örnek: “Kendi kaderini belirlemek” ne demek?'></textarea><button id='send' type='button'>Güvenli koçu dene</button><button id='raw' type='button'>Ham 4B yanıtını incele</button>
<script>const log=document.getElementById('log'),input=document.getElementById('input'),send=document.getElementById('send'),raw=document.getElementById('raw'),history=[];function add(who,text,cls){const p=document.createElement('p');p.className=cls;p.textContent=who+': '+text;log.appendChild(p);return p}function safeReply(message,choice){const t=message.toLocaleLowerCase('tr-TR');if(/ne demek|anlamad/.test(t))return 'Bu ifade, bir milletin kendisiyle ilgili kararları başka bir devletin değil kendi halkının vermesi demektir. Şıklarda karar alma hakkının millete ait olduğunu anlatan ifadeyi bulabilir misin?';if(/hangi anlayış|ne isted|birlikte kal/.test(t))return 'Soru, bu düşünceyi en iyi anlatan kavramı soruyor. Şıklarda milletin kendi kararını vermesi fikrine en yakın ifadeyi bulabilir misin?';if(/cumhuriyet/.test(t))return 'Cumhuriyet seçeneğini düşünmen anlaşılır. Ancak soru yönetim biçiminin adını değil, karar yetkisinin kime ait olduğunu soruyor; şıklarda buna odaklanan ifadeyi görebiliyor musun?';if(/kapitülasyon/.test(t)||choice==='E')return 'Kapitülasyonlar yabancılara tanınan ayrıcalıklarla ilgilidir. Bu durum bir ulusun kendi kararlarını vermesini güçlendirir mi, yoksa sınırlar mı?';if(choice==='B'||/manda/.test(t))return 'Mandacılıkta kararlar başka bir devletin etkisine açık olur. Bu, sorudaki kendi kararını verme düşüncesiyle aynı yönde mi?';if(choice==='C'||/saltanat/.test(t))return 'Bu soruda yönetimin adı değil, karar yetkisinin kime ait olduğu önemlidir. Seçtiğin ifade bu yetkiyi millete mi, başka bir güce mi veriyor?';return 'Önce soru kökündeki “kendi kararlarını verme” düşüncesine odaklanalım. Şıklardan hangisi bu hakkın millete ait olduğunu anlatıyor?'}function promptFor(message,choice){const prior=history.slice(-6).map(turn=>turn.role+': '+turn.text).join('\n');return 'Sen görme engelli bir lise öğrencisiyle konuşan sıcak, sabırlı bir AYT tarih koçusun. Öğrencinin son mesajına doğal biçimde cevap ver. Kavram sorusuna önce sade, en fazla iki cümlelik açıklama yap; sonra yalnız bir küçük düşünme sorusu sor. Öğrenci teşekkür ederse kısa ve nazikçe karşılık ver. Öğrenci bir şık önerirse onun gerekçesini konuş; doğru cevabı, harfini veya kesin çözümü söyleme. Yanıtın en fazla üç kısa cümle olsun.\n\nSoru: Bir ulusun kendi kaderini belirleme hakkını esas alan anlayış, Millî Mücadele’nin hangi düşünsel dayanağıyla ilişkilidir?\nSeçenekler: A) Millî egemenlik B) Mandacılık C) Saltanatın güçlenmesi D) Bölgesel yönetim E) Kapitülasyonlar\nÖğrencinin seçtiği şık: '+(choice||'yok')+'\nÖnceki konuşma:\n'+(prior||'Henüz konuşma yok.')+'\nÖğrenci: '+message+'\nKoç:'}function messageAndChoice(){return [input.value.trim()||'Bu soruyu çözemiyorum.',(document.querySelector('input[name="choice"]:checked')||{}).value]}function ask(){const [message,choice]=messageAndChoice();add('Öğrenci',message,'user');const reply=safeReply(message,choice);add('Koç',reply,'coach');history.push({role:'Öğrenci',text:message},{role:'Koç',text:reply});input.value=''}async function inspectRaw(){const [message,choice]=messageAndChoice();add('Öğrenci',message,'user');history.push({role:'Öğrenci',text:message});const line=add('4B aday model','inceleniyor...','coach');raw.disabled=true;try{const r=await fetch('/test-chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:promptFor(message,choice),max_tokens:160,temperature:.25})});const d=await r.json();const reply=d.text||'Model yanıt veremedi.';line.textContent='4B aday model: '+reply;history.push({role:'Koç',text:reply})}catch(e){line.textContent='4B aday model: Model yanıt veremedi.'}finally{raw.disabled=false;input.value=''}}send.addEventListener('click',ask);raw.addEventListener('click',inspectRaw);input.addEventListener('keydown',e=>{if(e.ctrlKey&&e.key==='Enter')ask()})</script></html>""")
            return
        if self.path != "/health":
            self.reply(HTTPStatus.NOT_FOUND, {"detail": "Bulunamadı"})
            return
        self.reply(HTTPStatus.OK, {"ready": True, "upstream": "llama.cpp"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path not in {"/generate", "/dialogue", "/test-chat"}:
            self.reply(HTTPStatus.NOT_FOUND, {"detail": "Bulunamadı"})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 1 <= size <= 7000:
                raise ValueError("İstek boyutu geçersiz")
            value = json.loads(self.rfile.read(size).decode("utf-8"))
            prompt = value["prompt"]
            max_tokens = value.get("max_tokens", 96)
            temperature = value.get("temperature", 0.2)
            token_limit = 192 if self.path in {"/test-chat", "/dialogue"} else 96
            if (not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 6000
                    or not isinstance(max_tokens, int) or not 1 <= max_tokens <= token_limit
                    or not isinstance(temperature, (int, float)) or not 0 <= temperature <= 1):
                raise ValueError("İstek alanları geçersiz")
        except (UnicodeDecodeError, ValueError, KeyError, TypeError, json.JSONDecodeError):
            self.reply(HTTPStatus.UNPROCESSABLE_ENTITY, {"detail": "Geçersiz üretim isteği"})
            return

        content = prompt if self.path == "/test-chat" else (
            f"{prompt}\n\n"
            "ÇIKIŞ KURALI: Yalnız Türkçe, tek bir soru cümlesi yaz ve soru işaretiyle bitir. "
            "Doğru cevap, şık, cevap anahtarı, çözüm, açıklama veya gerekçe yazma."
        )
        upstream_body = json.dumps({
            "messages": [{"role": "user", "content": content}],
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False,
            "chat_template_kwargs": {"enable_thinking": False},
        }).encode("utf-8")
        started = time.monotonic()
        try:
            request = Request(UPSTREAM, data=upstream_body,
                              headers={"Content-Type": "application/json"}, method="POST")
            with urlopen(request, timeout=60) as response:  # nosec B310 -- fixed loopback upstream
                result = json.loads(response.read().decode("utf-8"))
            text = result["choices"][0]["message"]["content"]
            if (not isinstance(text, str) or not text.strip()
                    or (self.path == "/generate" and not safe_early_question(text, prompt))
                    or (self.path == "/dialogue" and not safe_dialogue_reply(text))):
                raise ValueError("Boş model çıktısı")
        except (HTTPError, URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError, json.JSONDecodeError):
            self.reply(HTTPStatus.SERVICE_UNAVAILABLE, {"detail": "Yerel model yanıt veremedi"})
            return
        elapsed = int((time.monotonic() - started) * 1000)
        self.reply(HTTPStatus.OK, {"text": text.strip(), "first_token_ms": 0, "total_ms": elapsed})


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8082), Handler).serve_forever()
