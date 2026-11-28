"""Private T4 model-size/latency ablation for the answer-free active AYT input."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import re
import subprocess
import sys
import time
from pathlib import Path

INPUT = Path("/kaggle/input/datasets/muhammedcanozyasar/eristem-active-ayt-contextual-dense-ablation-v1/input.json")
INPUT_SCHEMA = "active-ayt-contextual-dense-ablation-input-v1"
OUTPUT_SCHEMA = "active-ayt-latency-model-ablation-rankings-v1"
TOP_K = 24
MAX_LENGTH = 2048
WARMUP_QUERIES = 5
LATENCY_REPETITIONS = 3
QUERY_INSTRUCTION = "Given a Turkish high-school history exam question and five answer choices, retrieve the textbook passage that directly supports resolving the question."
TOKEN_RE = re.compile(r"[a-zçğıöşü0-9]+", re.IGNORECASE)
FORBIDDEN_FIELDS = {"answer", "answer_key", "answer_label", "correct_choice", "worked_explanation", "evidence", "pdf_path", "raw_pdf"}
METHODS = (
    ("qwen3_4b_raw", "Qwen/Qwen3-Embedding-4B", "5cf2132abc99cad020ac570b19d031efec650f2b", True),
    ("qwen3_0_6b_raw", "Qwen/Qwen3-Embedding-0.6B", "97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3", True),
    ("bge_m3_raw", "BAAI/bge-m3", "5617a9f61b028005a4858fdac845db406aefb181", False),
)


def _canonical_sha256(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _tokens(value: str) -> list[str]:
    return TOKEN_RE.findall(value.translate(str.maketrans("Iİ", "ıi")).casefold())


def _rank_ids(scores, documents: list[dict]) -> list[str]:
    return [documents[index]["id"] for index in sorted(range(len(documents)), key=lambda index: (-float(scores[index]), documents[index]["id"]))]


def _sync(torch) -> None:
    if torch.cuda.is_available():
        torch.cuda.synchronize()


def _ensure_dependencies() -> None:
    try:
        import rank_bm25  # noqa: F401
        import sentence_transformers  # noqa: F401
        import transformers  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "sentence-transformers>=5", "transformers>=4.51", "rank-bm25"], check=True)


def _assert_input(data: dict) -> None:
    if data.get("schema") != INPUT_SCHEMA or FORBIDDEN_FIELDS & set(data):
        raise ValueError("Yalnız answer-free active ablation girdisi kabul edilir")
    if any(data.get(key) is not False for key in ("answer_key_accessed", "worked_explanation_accessed", "runtime_enabled", "qlora_enabled")):
        raise ValueError("Güvenlik bayrakları false olmalı")
    if not isinstance(data.get("documents"), list) or not isinstance(data.get("queries"), list):
        raise TypeError("Belge ve sorgular gerekli")
    if data.get("document_count") != len(data["documents"]) or data.get("query_count") != len(data["queries"]):
        raise ValueError("Girdi sayımları tutarsız")


def _bm25(documents: list[dict], queries: list[dict]):
    from rank_bm25 import BM25Okapi
    bm25 = BM25Okapi([_tokens(row["structural_search_text"]) for row in documents])
    rankings, latencies = {}, []
    for repeat in range(LATENCY_REPETITIONS):
        for query in queries:
            started = time.perf_counter()
            ids = _rank_ids(bm25.get_scores(_tokens(query["query"])), documents)
            latencies.append((time.perf_counter() - started) * 1000)
            if repeat == 0:
                rankings[query["id"]] = ids[:TOP_K]
    return rankings, latencies


def _dense(method: str, model_id: str, revision: str, instruction_aware: bool, documents: list[dict], queries: list[dict], torch):
    import numpy as np
    from sentence_transformers import SentenceTransformer

    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device != "cuda":
        raise RuntimeError("Bu T4 latency ablation CUDA gerektirir")
    model = SentenceTransformer(model_id, revision=revision, device=device, model_kwargs={"torch_dtype": torch.float16})
    model.max_seq_length = MAX_LENGTH
    model.eval()
    texts = [row["raw_search_text"] for row in documents]
    _sync(torch)
    started = time.perf_counter()
    vectors = model.encode(texts, batch_size=4, show_progress_bar=True, normalize_embeddings=True)
    _sync(torch)
    document_encoding_ms = (time.perf_counter() - started) * 1000
    formatted = lambda query: f"Instruct: {QUERY_INSTRUCTION}\nQuery: {query}" if instruction_aware else query
    for query in queries[:WARMUP_QUERIES]:
        model.encode([formatted(query["query"])], batch_size=1, show_progress_bar=False, normalize_embeddings=True)
    _sync(torch)
    rankings, total_ms, encode_ms, search_ms, tokenize_probe_ms = {}, [], [], [], []
    for repeat in range(LATENCY_REPETITIONS):
        for query in queries:
            text = formatted(query["query"])
            started = time.perf_counter()
            model.tokenize([text])
            tokenize_probe_ms.append((time.perf_counter() - started) * 1000)
            _sync(torch)
            started = time.perf_counter()
            vector = model.encode([text], batch_size=1, show_progress_bar=False, normalize_embeddings=True)[0]
            _sync(torch)
            encoded = (time.perf_counter() - started) * 1000
            started = time.perf_counter()
            ids = _rank_ids(np.asarray(vectors) @ np.asarray(vector), documents)
            searched = (time.perf_counter() - started) * 1000
            encode_ms.append(encoded)
            search_ms.append(searched)
            total_ms.append(encoded + searched)
            if repeat == 0:
                rankings[query["id"]] = ids[:TOP_K]
    metadata = {"ranker": "dense_exact_cosine", "representation": "raw_quote_v1", "model_id": model_id, "model_revision": revision, "instruction_aware": instruction_aware, "embedding_dimension": model.get_sentence_embedding_dimension()}
    del model
    torch.cuda.empty_cache()
    return rankings, total_ms, {"query_encode_ms": encode_ms, "exact_search_ms": search_ms, "tokenization_probe_ms": tokenize_probe_ms}, document_encoding_ms, metadata


def main() -> None:
    if not INPUT.is_file():
        raise FileNotFoundError(f"Private input bulunamadı: {INPUT}")
    data = json.loads(INPUT.read_text(encoding="utf-8"))
    _assert_input(data)
    _ensure_dependencies()
    import torch

    torch.manual_seed(20261128)
    torch.cuda.manual_seed_all(20261128)
    documents, queries = data["documents"], data["queries"]
    bm25_rankings, bm25_latencies = _bm25(documents, queries)
    rankings = {query["id"]: {"bm25_structural": bm25_rankings[query["id"]]} for query in queries}
    latencies = {"bm25_structural": bm25_latencies}
    breakdown = {"bm25_structural": {"query_total_ms": bm25_latencies}}
    encoding = {}
    metadata = {"bm25_structural": {"ranker": "bm25_okapi", "representation": "structural_context_v1", "model_id": None, "model_revision": None}}
    for method, model_id, revision, instruction_aware in METHODS:
        method_rankings, method_latencies, method_breakdown, encoding_ms, method_metadata = _dense(method, model_id, revision, instruction_aware, documents, queries, torch)
        for query in queries:
            rankings[query["id"]][method] = method_rankings[query["id"]]
        latencies[method] = method_latencies
        breakdown[method] = method_breakdown
        encoding[method] = round(encoding_ms, 3)
        metadata[method] = method_metadata
    output = {"schema": OUTPUT_SCHEMA, "input_sha256": _canonical_sha256(data), "corpus_checksum": data["corpus_checksum"], "document_manifest_sha256": data["document_manifest_sha256"], "document_count": len(documents), "query_count": len(queries), "top_k": TOP_K, "max_length": MAX_LENGTH, "warmup_queries": WARMUP_QUERIES, "latency_repetitions": LATENCY_REPETITIONS, "rankings": rankings, "latencies_by_method_ms": latencies, "timing_breakdown_ms": breakdown, "document_encoding_ms": encoding, "method_metadata": metadata, "environment": {"gpu": torch.cuda.get_device_name(0), "torch_version": torch.__version__, "transformers_version": importlib.metadata.version("transformers"), "sentence_transformers_version": importlib.metadata.version("sentence-transformers")}, "answer_key_accessed": False, "worked_explanation_accessed": False, "runtime_enabled": False, "qlora_enabled": False, "notice": "Answer-free offline candidate IDs and timing only; not a runtime or answer-generation artifact."}
    Path("/kaggle/working/active-ayt-latency-model-ablation-rankings-v1.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
