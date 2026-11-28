"""Private T4 runner for the active AYT contextual dense retrieval ablation.

It compares four fixed methods on one answer-free input: BM25/raw,
BM25/structural-context, Qwen dense/raw and Qwen dense/structural-context.
It exports IDs and aggregate execution metadata only; local code scores all
source/page/bbox labels after the run.
"""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import re
import subprocess
import sys
import time
from pathlib import Path

INPUT_SCHEMA = "active-ayt-contextual-dense-ablation-input-v1"
OUTPUT_SCHEMA = "active-ayt-contextual-dense-ablation-rankings-v1"
MODEL_ID = "Qwen/Qwen3-Embedding-4B"
MODEL_REVISION = "5cf2132abc99cad020ac570b19d031efec650f2b"
DATASET_HANDLE = "muhammedcanozyasar/eristem-active-ayt-contextual-dense-ablation-v1"
# Private datasets are mounted under the owner-qualified path in Kaggle scripts.
# This form is also used by the project's prior successful private evaluations.
INPUT = Path("/kaggle/input/datasets") / DATASET_HANDLE / "input.json"
QUERY_INSTRUCTION = (
    "Given a Turkish high-school history exam question and five answer choices, "
    "retrieve the textbook passage that directly supports resolving the question."
)
TOP_K = 24
MAX_LENGTH = 2048
BATCH_SIZE = 2
FORBIDDEN_FIELDS = {
    "answer", "answer_key", "answer_label", "correct_choice", "worked_explanation",
    "evidence", "pdf_path", "raw_pdf",
}
TOKEN_RE = re.compile(r"[a-zçğıöşü0-9]+", re.IGNORECASE)


def _canonical_sha256(value: dict) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def _tokens(value: str) -> list[str]:
    return TOKEN_RE.findall(value.translate(str.maketrans("Iİ", "ıi")).casefold())


def _rank_ids(scores, documents: list[dict]) -> list[str]:
    return [documents[index]["id"] for index in sorted(
        range(len(documents)), key=lambda index: (-float(scores[index]), documents[index]["id"])
    )]


def _assert_input(data: dict) -> None:
    if data.get("schema") != INPUT_SCHEMA:
        raise ValueError("Aktif contextual dense ablation girdisi gerekli")
    if FORBIDDEN_FIELDS & set(data):
        raise ValueError("Cevap veya kanıt etiketi GPU girdisine giremez")
    for flag in ("answer_key_accessed", "worked_explanation_accessed", "runtime_enabled", "qlora_enabled"):
        if data.get(flag) is not False:
            raise ValueError(f"{flag} false olmalı")
    documents, queries = data.get("documents"), data.get("queries")
    if not isinstance(documents, list) or not isinstance(queries, list) or not documents or not queries:
        raise ValueError("Belge ve sorgu listeleri gerekli")
    if data.get("document_count") != len(documents) or data.get("query_count") != len(queries):
        raise ValueError("Girdi sayımları bozuk")
    if len({row.get("id") for row in documents}) != len(documents):
        raise ValueError("Belge kimlikleri benzersiz olmalı")
    if len({row.get("id") for row in queries}) != len(queries):
        raise ValueError("Sorgu kimlikleri benzersiz olmalı")
    for row in documents:
        if not isinstance(row.get("raw_search_text"), str) or not isinstance(row.get("structural_search_text"), str):
            raise TypeError("İki arama temsili gerekli")
    if any(not isinstance(row.get("query"), str) for row in queries):
        raise ValueError("Sorgu metinleri gerekli")


def _ensure_dependencies() -> None:
    try:
        import rank_bm25  # noqa: F401
        import sentence_transformers  # noqa: F401
        import transformers  # noqa: F401
    except ImportError:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-q",
            "sentence-transformers>=5", "transformers>=4.51", "rank-bm25",
        ], check=True)


def main() -> None:
    if not INPUT.is_file():
        raise FileNotFoundError(f"Private Dataset girdisi bulunamadı: {INPUT}")
    data = json.loads(INPUT.read_text(encoding="utf-8"))
    _assert_input(data)
    _ensure_dependencies()

    import numpy as np
    import torch
    from rank_bm25 import BM25Okapi
    from sentence_transformers import SentenceTransformer

    torch.manual_seed(20261128)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(20261128)
    documents, queries = data["documents"], data["queries"]
    raw_texts = [row["raw_search_text"] for row in documents]
    structural_texts = [row["structural_search_text"] for row in documents]
    bm25_raw = BM25Okapi([_tokens(text) for text in raw_texts])
    bm25_structural = BM25Okapi([_tokens(text) for text in structural_texts])
    rankings = {}
    latencies = {method: [] for method in (
        "bm25_raw", "bm25_structural", "qwen_dense_raw", "qwen_dense_structural",
    )}

    for query in queries:
        started = time.perf_counter()
        raw = _rank_ids(bm25_raw.get_scores(_tokens(query["query"])), documents)
        latencies["bm25_raw"].append((time.perf_counter() - started) * 1000)
        started = time.perf_counter()
        structural = _rank_ids(bm25_structural.get_scores(_tokens(query["query"])), documents)
        latencies["bm25_structural"].append((time.perf_counter() - started) * 1000)
        rankings[query["id"]] = {"bm25_raw": raw[:TOP_K], "bm25_structural": structural[:TOP_K]}

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = SentenceTransformer(
        MODEL_ID, revision=MODEL_REVISION, device=device,
        model_kwargs={"torch_dtype": torch.float16} if device == "cuda" else {},
    )
    model.max_seq_length = MAX_LENGTH
    model.eval()
    encoded_documents_ms = {}
    for method, texts in (("qwen_dense_raw", raw_texts), ("qwen_dense_structural", structural_texts)):
        started = time.perf_counter()
        document_vectors = model.encode(
            texts, batch_size=BATCH_SIZE, show_progress_bar=True, normalize_embeddings=True,
        )
        encoded_documents_ms[method] = round((time.perf_counter() - started) * 1000, 3)
        for query in queries:
            started = time.perf_counter()
            query_vector = model.encode(
                [f"Instruct: {QUERY_INSTRUCTION}\nQuery: {query['query']}"],
                batch_size=1, show_progress_bar=False, normalize_embeddings=True,
            )[0]
            dense = _rank_ids(np.asarray(document_vectors) @ np.asarray(query_vector), documents)
            latencies[method].append((time.perf_counter() - started) * 1000)
            rankings[query["id"]][method] = dense[:TOP_K]

    output = {
        "schema": OUTPUT_SCHEMA,
        "input_sha256": _canonical_sha256(data),
        "corpus_checksum": data["corpus_checksum"],
        "document_manifest_sha256": data["document_manifest_sha256"],
        "embedding_model": MODEL_ID,
        "embedding_model_revision": MODEL_REVISION,
        "query_instruction": QUERY_INSTRUCTION,
        "document_count": len(documents),
        "query_count": len(queries),
        "top_k": TOP_K,
        "max_length": MAX_LENGTH,
        "batch_size": BATCH_SIZE,
        "rankings": rankings,
        "latencies_by_method_ms": latencies,
        "document_encoding_ms": encoded_documents_ms,
        "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        "torch_version": torch.__version__,
        "transformers_version": importlib.metadata.version("transformers"),
        "sentence_transformers_version": importlib.metadata.version("sentence-transformers"),
        "answer_key_accessed": False,
        "worked_explanation_accessed": False,
        "runtime_enabled": False,
        "qlora_enabled": False,
        "notice": (
            "Candidate IDs only. The run compares fixed representations on one input; "
            "it is not an approval, answer-generation or runtime retrieval artifact."
        ),
    }
    Path("/kaggle/working/active-ayt-contextual-dense-ablation-rankings-v1.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
