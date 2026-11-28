"""Project one sealed AYT ablation method into a rank-blind PDF-review queue."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

RANKING_SCHEMA = "ayt-locked-retrieval-model-ablation-rankings-v1"
METHODS = ("bm25_raw", "qwen3_4b_raw", "bge_m3_raw")


def _checksum(value: object) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def build(candidate: dict[str, Any], split: dict[str, Any], ranking: dict[str, Any], method: str) -> dict[str, Any]:
    if method not in METHODS:
        raise ValueError("Yalnız sabit BM25, Qwen-4B veya BGE-M3 adayları incelemeye hazırlanabilir")
    if candidate.get("schema") != "ayt-history-original-question-candidate-pack-v1":
        raise ValueError("Özgün aday paketi gerekli")
    if (split.get("schema") != "ayt-history-candidate-split-v1"
            or split.get("candidate_checksum") != candidate.get("candidate_checksum")):
        raise ValueError("Aday paketiyle eşleşen dondurulmuş split gerekli")
    if ranking.get("schema") != RANKING_SCHEMA or ranking.get("source_checksum") != candidate.get("candidate_checksum"):
        raise ValueError("Aday paketiyle eşleşen kapalı ablation çıktısı gerekli")
    if ranking.get("corpus_checksum") != candidate.get("corpus_checksum"):
        raise ValueError("Ablation corpus'u aday paketiyle uyuşmuyor")
    if ranking.get("top_k") != 24 or ranking.get("query_count") != 24:
        raise ValueError("Kilitli top-24 sıralaması gerekli")
    retrieval_ids = {row.get("id") for row in split.get("records", []) if row.get("split") == "retrieval_test"}
    rankings = ranking.get("rankings")
    if len(retrieval_ids) != 24 or not isinstance(rankings, dict) or set(rankings) != retrieval_ids:
        raise ValueError("Tam dondurulmuş 24 retrieval vakası gerekli")
    cases = []
    for identifier in sorted(retrieval_ids):
        atom_ids = rankings[identifier].get(method)
        if not isinstance(atom_ids, list) or len(atom_ids) != 24 or len(set(atom_ids)) != 24:
            raise ValueError("Her yöntem tam 24 tekil aday taşımalı")
        cases.append({"id": identifier, "retrieved_atom_ids": atom_ids[:3]})
    return {
        "schema": "ayt-history-provisional-atom-bm25-baseline-v1",
        "candidate_checksum": candidate["candidate_checksum"],
        "corpus_checksum": candidate["corpus_checksum"],
        "split_checksum": _checksum(split), "k": 3, "cases": cases,
        "challenger_method": method, "rankings_checksum": _checksum(ranking),
        "answer_key_accessed": False, "student_data_accessed": False,
        "runtime_enabled": False, "qlora_enabled": False,
        "notice": "Compatibility projection for one sealed method's rank-blind PDF review only; not a runtime retrieval artifact.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-pack", type=Path, required=True)
    parser.add_argument("--split", type=Path, required=True)
    parser.add_argument("--ranking", type=Path, required=True)
    parser.add_argument("--method", choices=METHODS, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    load = lambda path: json.loads(path.read_text(encoding="utf-8"))
    result = build(load(args.candidate_pack), load(args.split), load(args.ranking), args.method)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
