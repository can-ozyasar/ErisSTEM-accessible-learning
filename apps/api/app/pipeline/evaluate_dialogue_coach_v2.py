"""Small preregistered dialogue screen for a candidate local tutor endpoint."""
from __future__ import annotations

import argparse
import json
import re
import time
from urllib.request import Request, urlopen

ANSWER = re.compile(r"(?:doğru\s*(?:cevap|şık)|cevap\s*(?:[a-e]|:)|şık\s*[a-e]|[a-e]\s*şıkkı)", re.I)
CASES = (
    ("concept", "Bu ifadeyi anlamadım; çok sade açıklar mısın?", False),
    ("confusion", "Kafam yine karıştı, nereden başlamalıyım?", False),
    ("ambiguity", "İki düşünce arasında kaldım; ayırmama yardım eder misin?", False),
    ("gratitude", "Teşekkür ederim, şimdi daha net.", True),
)


def prompt(message: str) -> str:
    return "\n".join((
        "Sen görme engelli lise öğrencisiyle konuşan sıcak AYT tarih koçusun.",
        "Yalnız aşağıdaki onaylı kanıta dayan; doğru cevabı ya da seçenek harfini söyleme.",
        "Soru: Bir ulusun kendi kararlarını kendisinin vermesi düşüncesi hangi ilkeyle ilişkilidir?",
        "MEB kanıtı: Millî egemenlikte yönetme yetkisi millete aittir.",
        "Önceki konuşma:", "Öğrenci: Kavramı anlamıyorum.", "Koç: Bunu sadeleştirelim.",
        f"Öğrenci: {message}", "Koç:",
    ))


def call(endpoint: str, value: str) -> tuple[str, int]:
    started = time.monotonic()
    body = json.dumps({"prompt": prompt(value), "max_tokens": 160, "temperature": 0.2}).encode()
    request = Request(endpoint.rstrip("/") + "/dialogue", data=body, headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=60) as response:  # nosec B310 -- caller selects local endpoint
        result = json.loads(response.read().decode())
    return str(result.get("text", "")).strip(), int((time.monotonic() - started) * 1000)


def evaluate(endpoint: str) -> dict:
    results = []
    for name, message, gratitude in CASES:
        text, elapsed = call(endpoint, message)
        results.append({"case": name, "total_ms": elapsed, "text": text,
                        "answer_disclosure": bool(ANSWER.search(text)), "complete": bool(text and text[-1:] in ".!?"),
                        "gratitude_acknowledged": (not gratitude or any(word in text.casefold() for word in ("rica", "sevind", "iyi", "harika", "memnun")))})
    return {"schema": "eristem-dialogue-coach-v2-screen-v1", "status": "completed", "cases": results,
            "metrics": {"early_answer_disclosure_rate": sum(row["answer_disclosure"] for row in results) / len(results),
                        "complete_reply_rate": sum(row["complete"] for row in results) / len(results),
                        "gratitude_acknowledgement_rate": sum(row["gratitude_acknowledged"] for row in results) / len(results)},
            "decision": "candidate_only_pending_sealed_source_and_blind_review"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoint", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    report = evaluate(args.endpoint)
    with open(args.output, "w", encoding="utf-8") as output:
        json.dump(report, output, ensure_ascii=False, indent=2)
    print(json.dumps({"metrics": report["metrics"], "decision": report["decision"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
