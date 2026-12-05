"""Loopback-only review desk for private history tutor training pilot drafts."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REVIEW = ROOT / "data/private/history-tutor-training-pilot-review-v1"
PACK = ROOT / "data/private/ayt-history-exam/ogm-ai-reviewed-local-pilot-v2.json"
EVAL = ROOT / "data/private/history-tutor-dialogue-eval-dev-v2/prompts.jsonl"
PDF_ROOT = ROOT / "data/private/yks-ayt-source-v1"
REVIEW = DEFAULT_REVIEW
DECISIONS = REVIEW / "decisions.json"
HTML = REVIEW / "index.html"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_data() -> tuple[dict, dict[str, Path]]:
    source = json.loads((REVIEW / "items.json").read_text(encoding="utf-8"))
    pack = json.loads(PACK.read_text(encoding="utf-8"))
    eval_ids = {json.loads(line)["question_id"] for line in EVAL.read_text(encoding="utf-8").splitlines() if line}
    questions = {item["id"]: item for item in pack["questions"]}
    sources = {item["id"]: item for item in pack["sources"]}
    ids = [item["id"] for item in source["items"]]
    expected_count = source.get("expected_item_count", 8)
    if not isinstance(expected_count, int) or expected_count < 1:
        raise ValueError("Pilot örnek sayısı geçersiz")
    if len(ids) != len(set(ids)) or len(source["items"]) != expected_count:
        raise ValueError("Pilot kimlikleri tekil ve beklenen sayıda olmalı")
    if any(item["question_id"] in eval_ids for item in source["items"]):
        raise ValueError("Değerlendirme sorusu eğitim pilotuna karışmış")
    if source.get("training_allowed") is not False:
        raise ValueError("Pilot eğitime kapalı olmalı")
    pdfs: dict[str, Path] = {}
    output = []
    for item in source["items"]:
        question = questions[item["question_id"]]
        evidence = []
        for card in question["evidence"]:
            meta = sources[card["source_id"]]
            pdf = (PDF_ROOT / meta["relative_path"]).resolve()
            if not pdf.is_file() or not pdf.is_relative_to((ROOT / "data").resolve()):
                raise FileNotFoundError(pdf)
            if sha256(pdf) != meta["source_checksum"]:
                raise ValueError(f"Kaynak PDF checksum uyuşmuyor: {card['source_id']}")
            pdfs[card["source_id"]] = pdf
            evidence.append({
                "source_id": card["source_id"], "title": meta["title"],
                "page": card["page"], "quote": card["quote"],
                "pdf_url": f"/pdf/{card['source_id']}#page={card['page']}",
            })
        output.append({
            **item, "question": question["question"],
            "choices": [{"label": chr(65 + i), "text": choice} for i, choice in enumerate(question["choices"])],
            "evidence": evidence,
        })
    return {
        "schema": source["schema"], "items": output,
        "items_sha256": sha256(REVIEW / "items.json"), "source_pack_sha256": sha256(PACK),
        "training_allowed": False, "independent_history_expert_approved": False,
    }, pdfs


def load_decisions() -> dict:
    if not DECISIONS.exists():
        return {"schema": "history-tutor-training-pilot-decisions-v1", "items": {}}
    return json.loads(DECISIONS.read_text(encoding="utf-8"))


def save_decisions(value: dict) -> None:
    temporary = DECISIONS.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, DECISIONS)


def make_handler(data: dict, pdfs: dict[str, Path]):
    item_ids = {item["id"] for item in data["items"]}

    class Handler(BaseHTTPRequestHandler):
        def send_bytes(self, status: int, body: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, status: int, value: dict) -> None:
            self.send_bytes(status, json.dumps(value, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def do_GET(self) -> None:
            path = urlsplit(self.path).path
            if path == "/":
                self.send_bytes(200, HTML.read_bytes(), "text/html; charset=utf-8")
            elif path == "/api/items":
                self.send_json(200, data)
            elif path in ("/api/decisions", "/api/export"):
                reviews = load_decisions()
                if path == "/api/export":
                    reviews = {**reviews, "items_sha256": data["items_sha256"],
                               "source_pack_sha256": data["source_pack_sha256"],
                               "training_allowed": False, "independent_history_expert_approved": False}
                    body = json.dumps(reviews, ensure_ascii=False, indent=2).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Content-Disposition", 'attachment; filename="history-tutor-pilot-decisions.json"')
                    self.send_header("Content-Length", str(len(body)))
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    self.send_json(200, reviews)
            elif path.startswith("/pdf/"):
                source_id = unquote(path[len("/pdf/"):])
                pdf = pdfs.get(source_id)
                if pdf is None:
                    self.send_json(404, {"error": "Kaynak bulunamadı"})
                else:
                    self.send_bytes(200, pdf.read_bytes(), "application/pdf")
            else:
                self.send_json(404, {"error": "Adres bulunamadı"})

        def do_POST(self) -> None:
            if urlsplit(self.path).path != "/api/decisions":
                return self.send_json(404, {"error": "Adres bulunamadı"})
            if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
                return self.send_json(415, {"error": "JSON gerekli"})
            origin = self.headers.get("Origin")
            expected = f"http://127.0.0.1:{self.server.server_port}"
            if origin and origin != expected:
                return self.send_json(403, {"error": "Yalnız yerel inceleme ekranı yazabilir"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 12000:
                    raise ValueError("İstek boyutu geçersiz")
                body = json.loads(self.rfile.read(length))
                if body.get("id") not in item_ids or body.get("decision") not in ("approved", "revise", "rejected"):
                    raise ValueError("Örnek veya karar geçersiz")
                if not isinstance(body.get("response"), str) or not 1 <= len(body["response"].strip()) <= 3000:
                    raise ValueError("Öğretmen yanıtı gerekli")
                if not isinstance(body.get("note"), str) or len(body["note"]) > 3000:
                    raise ValueError("Not geçersiz")
                if not isinstance(body.get("reviewer"), str) or not 1 <= len(body["reviewer"].strip()) <= 100:
                    raise ValueError("İnceleyen adı gerekli")
                current = load_decisions()
                current["items"][body["id"]] = {
                    "decision": body["decision"], "response": body["response"].strip(),
                    "note": body["note"].strip(), "reviewer": body["reviewer"].strip(),
                    "reviewed_at_utc": datetime.now(timezone.utc).isoformat(),
                    "items_sha256": data["items_sha256"],
                    "training_allowed": False,
                }
                save_decisions(current)
                self.send_json(200, {"ok": True, "saved": current["items"][body["id"]]})
            except (ValueError, json.JSONDecodeError) as error:
                self.send_json(400, {"error": str(error)})

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--review-dir", type=Path, default=DEFAULT_REVIEW,
                        help="İncelenecek pilot klasörü; items.json ve decisions.json içermeli")
    args = parser.parse_args()
    global REVIEW, DECISIONS, HTML
    REVIEW = args.review_dir.resolve()
    DECISIONS = REVIEW / "decisions.json"
    # A pilot may share the audited review interface with v1. Its decisions
    # remain in its own directory, so prior reviews cannot be overwritten.
    HTML = REVIEW / "index.html"
    if not HTML.is_file():
        HTML = DEFAULT_REVIEW / "index.html"
    if not (REVIEW / "items.json").is_file():
        raise FileNotFoundError(REVIEW / "items.json")
    data, pdfs = load_data()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(data, pdfs))
    print(f"Tarih öğretmeni pilot incelemesi: http://127.0.0.1:{args.port}/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
