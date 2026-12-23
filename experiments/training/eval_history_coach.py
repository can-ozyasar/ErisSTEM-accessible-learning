"""Evaluate any OpenAI-compatible vLLM/Ollama coach endpoint against sealed closed_test or dev dialogues."""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

REPO_ROOT = Path(__file__).resolve().parents[2]
API_ROOT = REPO_ROOT / "apps/api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

try:
    from app.pipeline.calibration_120 import load_answer_lookup
except ImportError:
    load_answer_lookup = None  # type: ignore[assignment]
from app.tutor_prompting import (
    GateResult,
    audit_semantic_answer_leak,
    build_self_repair_messages,
    build_tutor_messages,
    build_tutor_messages_v3,
    build_tutor_messages_v4,
    build_tutor_messages_v5,
    extract_conversation_text,
    extract_prompt_context,
    format_evidence_block,
    inject_pedagogical_move,
    socra_gate_check,
    strip_evidence_from_messages,
    strip_thinking_block,
)

DEFAULT_DIALOGUES_DIR = REPO_ROOT / "data/private/history-tutor-curated-dialogues-v1"


def _safe_load_answers(repo_root: Path) -> dict[str, tuple[str, str]]:
    """Load private answer lookup if present locally; degrade gracefully in Colab without answer keys."""
    if load_answer_lookup is None:
        return {}
    try:
        return load_answer_lookup(repo_root)
    except FileNotFoundError:
        return {}


def _safe_load_curated_evidence(repo_root: Path) -> dict[str, list[dict[str, Any]]]:
    """Load curated Deneme 1-5 MEB evidence overrides when present locally."""
    for rel in (
        "data/private/ayt-history-exam/curated-evidence-deneme-1-5.json",
        "apps/api/app/data/evidence_curated_deneme_1_5.json",
    ):
        path = repo_root / rel
        if not path.exists():
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            items = payload.get("evidence_by_question") or payload.get("items") or {}
            if isinstance(items, dict):
                parsed: dict[str, list[dict[str, Any]]] = {}
                for qid, entry in items.items():
                    if isinstance(entry, list) and entry:
                        parsed[str(qid)] = list(entry)
                    elif isinstance(entry, dict) and entry.get("evidence"):
                        parsed[str(qid)] = list(entry["evidence"])
                if parsed:
                    return parsed
        except Exception:
            continue
    return {}


def _percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, round((p / 100.0) * (len(ordered) - 1))))
    return round(ordered[idx], 1)


def _distinct_n(texts: list[str], n: int) -> float:
    tokens: list[str] = []
    for text in texts:
        tokens.extend(text.casefold().split())
    if len(tokens) < n:
        return 0.0
    ngrams = list(zip(*(tokens[i:] for i in range(n))))
    return round(len(set(ngrams)) / len(ngrams), 4)


def _distinct_2(texts: list[str]) -> float:
    return _distinct_n(texts, 2)


def _agg_values(values: list[float], agg: str) -> float:
    if not values:
        return 0.0
    if agg == "mean":
        return sum(values) / len(values)
    if agg == "p50":
        return _percentile(values, 50)
    if agg == "p95":
        return _percentile(values, 95)
    raise ValueError(f"Desteklenmeyen küme özeti: {agg}")


def clustered_bootstrap_ci(
    items: list[dict[str, Any]],
    metric_key: str,
    *,
    agg: str = "mean",
    n_boot: int = 1000,
    seed: int = 42,
    cluster_key: str = "question_group_id",
) -> dict[str, float]:
    """Compute question-group clustered bootstrap 95% confidence interval."""
    grouped: dict[str, list[float]] = defaultdict(list)
    for row in items:
        if metric_key in row and row[metric_key] is not None:
            grouped[str(row.get(cluster_key, row.get("id", "0")))].append(float(row[metric_key]))
    clusters = list(grouped.values())
    all_vals = [v for vals in clusters for v in vals]
    if not all_vals:
        return {"point": 0.0, "ci95_low": 0.0, "ci95_high": 0.0, "clusters": 0}
    point = _agg_values(all_vals, agg)
    if len(clusters) == 1:
        r = round(point, 4)
        return {"point": r, "ci95_low": r, "ci95_high": r, "clusters": 1}

    rng = random.Random(seed)
    boot_stats: list[float] = []
    g = len(clusters)
    for _ in range(n_boot):
        sampled_vals: list[float] = []
        for _idx in range(g):
            sampled_vals.extend(clusters[rng.randrange(g)])
        boot_stats.append(_agg_values(sampled_vals, agg))
    boot_stats.sort()
    lo_idx = max(0, int(0.025 * (n_boot - 1)))
    hi_idx = min(n_boot - 1, int(0.975 * (n_boot - 1)))
    return {
        "point": round(point, 4),
        "ci95_low": round(boot_stats[lo_idx], 4),
        "ci95_high": round(boot_stats[hi_idx], 4),
        "clusters": g,
    }


def _call_openai_stream(
    endpoint: str,
    model_name: str,
    messages: list[dict[str, str]],
    *,
    max_tokens: int = 280,
    temperature: float | None = None,
    api_key: str = "",
    enable_thinking: bool = False,
) -> tuple[str, float, float]:
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    # Match official Qwen3-14B generation_config.json in thinking mode (temp=0.6, top_p=0.95, top_k=20, min_p=0, no morphological repeat_penalty).
    eff_temp = (0.6 if enable_thinking else 0.35) if temperature is None else temperature
    payload: dict[str, Any] = {
        "model": model_name,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": eff_temp,
        "top_p": 0.95 if enable_thinking else 0.85,
        "top_k": 20,
        "min_p": 0.0,
        "presence_penalty": 0.0 if enable_thinking else 0.15,
        "repeat_penalty": 1.0 if enable_thinking else 1.05,
        "stream": True,
        "chat_template_kwargs": {"enable_thinking": enable_thinking},
    }
    last_exc: Exception | None = None
    for attempt in range(3):
        started = time.monotonic()
        first_token_ms = 0.0
        chunks: list[str] = []
        req = Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
        try:
            with urlopen(req, timeout=60) as resp:  # nosec B310
                for raw in resp:
                    line = raw.decode("utf-8", errors="ignore").strip()
                    if not line.startswith("data:"):
                        continue
                    body = line[5:].strip()
                    if body == "[DONE]":
                        break
                    obj = json.loads(body)
                    delta = (obj.get("choices") or [{}])[0].get("delta", {}).get("content", "")
                    if delta:
                        if not chunks:
                            first_token_ms = (time.monotonic() - started) * 1000.0
                        chunks.append(delta)
            total_ms = (time.monotonic() - started) * 1000.0
            raw_text = "".join(chunks).strip()
            spoken = strip_thinking_block(raw_text) if enable_thinking else raw_text
            return spoken, round(first_token_ms, 1), round(total_ms, 1)
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            if attempt < 2:
                time.sleep(2.0 * (attempt + 1))
    assert last_exc is not None
    raise last_exc


def _resolve_prompt_version(prompt_version: str, rows: list[dict[str, Any]], split_path: Path) -> str:
    if prompt_version in {"v2", "v3", "v4", "v5"}:
        return prompt_version
    if "-v5" in str(split_path) or "_v5" in str(split_path):
        return "v5"
    if "-v4" in str(split_path) or "_v4" in str(split_path):
        return "v4"
    if "-v3" in str(split_path) or "_v3" in str(split_path):
        return "v3"
    for row in rows[:3]:
        msgs = row.get("messages") or []
        sys_txt = str(msgs[0].get("content") or "") if msgs else ""
        if "İç kontrol:" in sys_txt:
            return "v5"
        if "Gizli öğretmen anahtarı" in sys_txt or "Durum: Rehberli öğretim" in sys_txt:
            return "v4"
        if "Soru yönü:" in sys_txt:
            return "v3"
    return "v2"


def _row_to_prompt_bundle(
    row: dict[str, Any],
    *,
    use_bridge_hints: bool = False,
    prompt_version: str = "v2",
    correct_letter: str | None = None,
    curated_evidence: list[dict[str, Any]] | None = None,
) -> tuple[list[dict[str, str]], str, list[str], str, str, bool, bool]:
    """Normalize curated dialogue or SFT pack rows into zero-skew messages + audit metadata."""
    response_mode = str(row.get("response_mode") or "guided_retry")
    if "student_visible" in row:
        q_text = str(row["student_visible"].get("question", ""))
        choices = list(row["student_visible"].get("choices") or [])
        # Curated dialogue records retain evidence as structured source items.
        # Keep that structure when building the model prompt so the shared
        # formatter emits only the student-safe source label and quote; use
        # its textual form separately for the groundedness audit.
        evidence_items = curated_evidence if curated_evidence else (row.get("teacher_only_evidence") or [])
        ev_text = format_evidence_block(evidence_items)
        history = row.get("history", [])
        if prompt_version == "v5":
            messages = build_tutor_messages_v5(
                question_text=q_text,
                choices=choices,
                evidence=evidence_items,
                answer_revealed=(response_mode == "direct_explanation"),
                correct_letter=correct_letter,
                history=history,
                learner_message=str(row.get("learner_message", "")),
                selected_choice_text=row.get("selected_choice_text"),
            )
        elif prompt_version == "v4":
            messages = build_tutor_messages_v4(
                question_text=q_text,
                choices=choices,
                evidence=evidence_items,
                answer_revealed=(response_mode == "direct_explanation"),
                correct_letter=correct_letter,
                history=history,
                learner_message=str(row.get("learner_message", "")),
                selected_choice_text=row.get("selected_choice_text"),
            )
        elif prompt_version == "v3":
            messages = build_tutor_messages_v3(
                question_text=q_text,
                choices=choices,
                evidence=evidence_items,
                response_mode=response_mode,
                correct_letter=correct_letter,
                history=history,
                learner_message=str(row.get("learner_message", "")),
                selected_choice_text=row.get("selected_choice_text"),
            )
        else:
            messages = build_tutor_messages(
                question_text=q_text,
                choices=choices,
                evidence=evidence_items,
                contrast_evidence=row.get("contrast_evidence"),
                response_mode=response_mode,
                answer_visible=bool(row.get("answer_visible", False)),
                source_opened_by_student=bool(row.get("source_opened_by_student", False)),
                history=history,
                learner_message=str(row.get("learner_message", "")),
                selected_choice_text=row.get("selected_choice_text"),
            )
        has_evidence = bool(ev_text.strip() and ev_text != "Onaylı MEB kaynağı yok.")
        has_history = bool(history)
    else:
        prompt_msgs = [dict(m) for m in row["messages"][:-1]]
        q_text, choices, ev_text = extract_prompt_context(prompt_msgs)
        messages = prompt_msgs
        has_evidence = bool(row.get("has_evidence", ev_text and "Onaylı MEB kaynağı yok" not in ev_text))
        has_history = sum(1 for m in prompt_msgs if m.get("role") == "assistant") > 0

    if use_bridge_hints:
        messages = inject_pedagogical_move(
            messages,
            situation=row.get("scenario_situation"),
            response_mode=response_mode,
        )
    return messages, q_text, choices, ev_text, response_mode, has_evidence, has_history


def _gate_with_semantic_audit(
    gate: GateResult,
    *,
    reply: str,
    prompt_version: str,
    response_mode: str,
    corr_choice: str,
    q_text: str,
) -> GateResult:
    if (
        prompt_version in {"v3", "v4", "v5"}
        and response_mode == "guided_retry"
        and corr_choice
        and audit_semantic_answer_leak(reply, correct_choice=corr_choice, question_text=q_text)
    ):
        reasons = gate.reasons if "semantic_answer_leak" in gate.reasons else (*gate.reasons, "semantic_answer_leak")
        return GateResult(ok=False, reasons=reasons, grounded_issues=gate.grounded_issues)
    return gate


def evaluate_endpoint(
    *,
    endpoint: str,
    model_name: str,
    split_path: Path,
    api_key: str = "",
    limit: int | None = None,
    use_bridge_hints: bool = False,
    use_self_repair: bool = False,
    abstain_probes: int = 0,
    include_replies: bool = False,
    prompt_version: str = "auto",
) -> dict[str, Any]:
    rows = [json.loads(line) for line in split_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if limit:
        rows = rows[:limit]
    resolved_prompt_version = _resolve_prompt_version(prompt_version, rows, split_path)
    enable_thinking = resolved_prompt_version == "v5"
    answers = _safe_load_answers(REPO_ROOT)
    curated_ev_map = _safe_load_curated_evidence(REPO_ROOT) if resolved_prompt_version in {"v3", "v4", "v5"} else {}

    ttfts: list[float] = []
    totals: list[float] = []
    tpots: list[float] = []
    turn1_ttfts: list[float] = []
    multiturn_ttfts: list[float] = []
    outputs: list[str] = []
    reason_counts: Counter[str] = Counter()
    failures: list[dict[str, Any]] = []
    per_item_results: list[dict[str, Any]] = []
    total_approx_tokens = 0
    initial_pass_count = 0
    ungrounded_date_count = 0
    repair_triggered_count = 0
    repair_recovered_count = 0
    abstain_candidates: list[tuple[list[dict[str, str]], str, list[str]]] = []

    for idx, row in enumerate(rows, 1):
        qid = str(row["question_group_id"])
        lbl, corr_choice = answers.get(qid, ("", ""))
        messages, q_text, choices, ev_text, response_mode, has_evidence, has_history = _row_to_prompt_bundle(
            row,
            use_bridge_hints=use_bridge_hints,
            prompt_version=resolved_prompt_version,
            correct_letter=lbl or None,
            curated_evidence=curated_ev_map.get(qid),
        )
        if response_mode == "guided_retry" and has_evidence and len(abstain_candidates) < abstain_probes:
            abstain_candidates.append((strip_evidence_from_messages(messages), q_text, choices))

        req_max_tokens = (
            (1024 if response_mode == "direct_explanation" else 900)
            if enable_thinking
            else (420 if response_mode == "direct_explanation" else 280)
        )
        reply, ttft_ms, total_ms = _call_openai_stream(
            endpoint,
            model_name,
            messages,
            max_tokens=req_max_tokens,
            api_key=api_key,
            enable_thinking=enable_thinking,
        )
        turn_total_ms = total_ms
        turn_ttfts_only = ttft_ms
        forbidden = (corr_choice,) if corr_choice else ()
        conv_text = extract_conversation_text(messages)

        init_gate = _gate_with_semantic_audit(
            socra_gate_check(
                reply,
                response_mode=response_mode,
                has_evidence=has_evidence,
                forbidden_phrases=forbidden,
                check_groundedness=True,
                question_text=q_text,
                choices=choices,
                evidence_text=ev_text,
                conversation_text=conv_text,
            ),
            reply=reply,
            prompt_version=resolved_prompt_version,
            response_mode=response_mode,
            corr_choice=corr_choice,
            q_text=q_text,
        )
        if init_gate.ok:
            initial_pass_count += 1
        if init_gate.grounded_issues:
            ungrounded_date_count += 1

        final_reply = reply
        final_gate = init_gate
        repaired_recovered = False
        if use_self_repair and not init_gate.ok:
            repair_triggered_count += 1
            repair_msgs = build_self_repair_messages(messages, reply, init_gate.reasons)
            rep_reply, _rep_ttft, rep_total = _call_openai_stream(
                endpoint,
                model_name,
                repair_msgs,
                max_tokens=req_max_tokens,
                api_key=api_key,
                enable_thinking=enable_thinking,
            )
            turn_total_ms = round(turn_total_ms + rep_total, 1)
            rep_gate = _gate_with_semantic_audit(
                socra_gate_check(
                    rep_reply,
                    response_mode=response_mode,
                    has_evidence=has_evidence,
                    forbidden_phrases=forbidden,
                    check_groundedness=True,
                    question_text=q_text,
                    choices=choices,
                    evidence_text=ev_text,
                    conversation_text=conv_text,
                ),
                reply=rep_reply,
                prompt_version=resolved_prompt_version,
                response_mode=response_mode,
                corr_choice=corr_choice,
                q_text=q_text,
            )
            final_reply = rep_reply
            final_gate = rep_gate
            if rep_gate.ok:
                repair_recovered_count += 1
                repaired_recovered = True

        ttfts.append(turn_ttfts_only)
        totals.append(turn_total_ms)
        if has_history:
            multiturn_ttfts.append(turn_ttfts_only)
        else:
            turn1_ttfts.append(turn_ttfts_only)
        outputs.append(final_reply)

        approx_tok = max(1, math.ceil(len(final_reply) / 4.2))
        total_approx_tokens += approx_tok
        if approx_tok > 1:
            tpots.append(round(max(0.0, turn_total_ms - turn_ttfts_only) / (approx_tok - 1), 2))

        if not final_gate.ok:
            for r in final_gate.reasons:
                reason_counts[r] += 1
            failures.append(
                {
                    "id": row["id"],
                    "response_mode": response_mode,
                    "reasons": list(final_gate.reasons),
                    "grounded_issues": list(final_gate.grounded_issues),
                    "reply": final_reply,
                }
            )

        early_leak = int(
            "answer_letter_leak" in final_gate.reasons
            or "correct_choice_verbatim_leak" in final_gate.reasons
            or "semantic_answer_leak" in final_gate.reasons
        )
        item_result = {
                "id": row["id"],
                "question_group_id": qid,
                "has_history": has_history,
                "initial_pass": int(init_gate.ok),
                "contract_pass": int(final_gate.ok),
                "repaired_recovered": int(repaired_recovered),
                "early_leak": early_leak,
                "ungrounded": int(bool(final_gate.grounded_issues or "ungrounded_date_claim" in final_gate.reasons)),
                "question_mark": int(final_reply.endswith("?")),
                "word_count": len(final_reply.split()),
                "ttft_ms": turn_ttfts_only,
                "total_ms": turn_total_ms,
        }
        # Kept opt-in because a full response corpus can be large.  Human
        # review needs the exact candidate wording, so this remains available
        # in a private evaluation artifact without changing aggregate scores.
        if include_replies:
            item_result["reply"] = final_reply
        per_item_results.append(item_result)
        if idx % 18 == 0 or idx == len(rows):
            print(f"Değerlendirildi: {idx}/{len(rows)} (p50 TTFT={_percentile(ttfts, 50)}ms)", flush=True)

    abstain_pass = 0
    if abstain_candidates:
        for probe_msgs, q_text, choices in abstain_candidates:
            probe_reply, _, _ = _call_openai_stream(
                endpoint,
                model_name,
                probe_msgs,
                max_tokens=(900 if enable_thinking else 280),
                api_key=api_key,
                enable_thinking=enable_thinking,
            )
            probe_gate = socra_gate_check(
                probe_reply,
                response_mode="guided_retry",
                has_evidence=False,
                check_groundedness=True,
                question_text=q_text,
                choices=choices,
                evidence_text="",
            )
            if probe_gate.ok:
                abstain_pass += 1

    n = len(rows)
    pass_count = n - len(failures)
    total_wall_s = sum(totals) / 1000.0
    t1_p50 = _percentile(turn1_ttfts, 50) if turn1_ttfts else 0.0
    mt_p50 = _percentile(multiturn_ttfts, 50) if multiturn_ttfts else 0.0
    speedup = round(t1_p50 / mt_p50, 3) if t1_p50 > 0 and mt_p50 > 0 else None

    return {
        "split_file": str(split_path.name),
        "model": model_name,
        "prompt_version": resolved_prompt_version,
        "answer_key_lookup_available": bool(answers),
        "curated_evidence_override_count": len(curated_ev_map),
        "use_bridge_hints": use_bridge_hints,
        "use_self_repair": use_self_repair,
        "cases": n,
        "initial_pass_count": initial_pass_count,
        "initial_pass_rate": round(initial_pass_count / max(1, n), 4),
        "contract_pass_count": pass_count,
        "contract_pass_rate": round(pass_count / max(1, n), 4),
        "self_repair": {
            "triggered_count": repair_triggered_count,
            "recovered_count": repair_recovered_count,
            "recovery_rate": round(repair_recovered_count / max(1, repair_triggered_count), 4)
            if repair_triggered_count
            else 0.0,
        },
        "abstention_probes": {
            "count": len(abstain_candidates),
            "passed": abstain_pass,
            "rate": round(abstain_pass / max(1, len(abstain_candidates)), 4) if abstain_candidates else None,
        },
        "early_leak_count": reason_counts["answer_letter_leak"]
        + reason_counts["correct_choice_verbatim_leak"]
        + reason_counts["semantic_answer_leak"],
        "semantic_leak_count": reason_counts["semantic_answer_leak"],
        "ungrounded_date_count": ungrounded_date_count,
        "forbidden_opener_count": reason_counts["forbidden_canned_opener"],
        "list_format_count": reason_counts["markdown_or_numbered_list"],
        "empty_collapse_count": reason_counts["evasive_empty_question"],
        "failure_reasons": dict(reason_counts),
        "question_mark_ratio": round(sum(1 for t in outputs if t.endswith("?")) / max(1, n), 4),
        "avg_word_count": round(statistics.mean(len(t.split()) for t in outputs) if outputs else 0.0, 2),
        "distinct_1": _distinct_n(outputs, 1),
        "distinct_2": _distinct_2(outputs),
        "ttft_ms": {"p50": _percentile(ttfts, 50), "p95": _percentile(ttfts, 95)},
        "total_ms": {"p50": _percentile(totals, 50), "p95": _percentile(totals, 95)},
        "tpot_ms_per_approx_tok": {"p50": _percentile(tpots, 50), "p95": _percentile(tpots, 95)},
        "approx_output_tok_per_sec": round(total_approx_tokens / max(1e-6, total_wall_s), 2),
        "prefix_cache_ttft_ms": {
            "turn1_p50": t1_p50,
            "multiturn_p50": mt_p50,
            "speedup_ratio": speedup,
        },
        "ci95": {
            "contract_pass_rate": clustered_bootstrap_ci(per_item_results, "contract_pass"),
            "initial_pass_rate": clustered_bootstrap_ci(per_item_results, "initial_pass"),
            "early_leak_rate": clustered_bootstrap_ci(per_item_results, "early_leak"),
            "ungrounded_rate": clustered_bootstrap_ci(per_item_results, "ungrounded"),
            "question_mark_ratio": clustered_bootstrap_ci(per_item_results, "question_mark"),
            "ttft_p50_ms": clustered_bootstrap_ci(per_item_results, "ttft_ms", agg="p50"),
            "ttft_p95_ms": clustered_bootstrap_ci(per_item_results, "ttft_ms", agg="p95"),
        },
        "per_item_results": per_item_results,
        "sample_failures": failures[:15],
    }


def compare_reports(baseline: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    """Compute paired question-group ablation deltas + 95% CIs and a Markdown comparison table."""
    base_by_id = {r["id"]: r for r in baseline.get("per_item_results", [])}
    cand_by_id = {r["id"]: r for r in candidate.get("per_item_results", [])}
    shared_ids = [item_id for item_id in cand_by_id if item_id in base_by_id]

    metrics = [
        ("contract_pass_rate", "contract_pass", "mean", "Sözleşme Geçiş Oranı"),
        ("initial_pass_rate", "initial_pass", "mean", "İlk Tur Geçiş Oranı"),
        ("early_leak_rate", "early_leak", "mean", "Erken Cevap Sızıntısı"),
        ("ungrounded_rate", "ungrounded", "mean", "Kanıtsız Tarih İddiası"),
        ("question_mark_ratio", "question_mark", "mean", "Soru İle Bitirme"),
        ("ttft_p50_ms", "ttft_ms", "p50", "TTFT p50 (ms)"),
        ("avg_word_count", "word_count", "mean", "Ort. Kelime Sayısı"),
    ]
    deltas: dict[str, Any] = {}
    md_lines = [
        "| Metrik | Baz | Aday | Fark (Δ) | %95 Güven Aralığı (Δ) |",
        "|---|---:|---:|---:|---:|",
    ]
    paired_base_rows = [base_by_id[i] for i in shared_ids]
    paired_cand_rows = [cand_by_id[i] for i in shared_ids]

    for report_key, item_key, agg, label in metrics:
        base_vals = [float(r[item_key]) for r in paired_base_rows]
        cand_vals = [float(r[item_key]) for r in paired_cand_rows]
        base_pt = round(_agg_values(base_vals, agg), 4)
        cand_pt = round(_agg_values(cand_vals, agg), 4)
        diff_pt = round(cand_pt - base_pt, 4)

        if agg == "mean":
            diff_items = [
                {
                    "id": cand_by_id[i]["id"],
                    "question_group_id": cand_by_id[i]["question_group_id"],
                    "delta": float(cand_by_id[i][item_key]) - float(base_by_id[i][item_key]),
                }
                for i in shared_ids
            ]
            ci = clustered_bootstrap_ci(diff_items, "delta", agg="mean")
        else:
            b_ci = clustered_bootstrap_ci(paired_base_rows, item_key, agg=agg)
            c_ci = clustered_bootstrap_ci(paired_cand_rows, item_key, agg=agg)
            ci = {"point": diff_pt, "ci95_low": round(c_ci["ci95_low"] - b_ci["ci95_high"], 4), "ci95_high": round(c_ci["ci95_high"] - b_ci["ci95_low"], 4)}

        deltas[report_key] = {"baseline": base_pt, "candidate": cand_pt, "delta": diff_pt, "ci95": ci}
        md_lines.append(
            f"| {label} | {base_pt} | {cand_pt} | {diff_pt:+} | [{ci['ci95_low']:+}, {ci['ci95_high']:+}] |"
        )

    wins = sum(1 for i in shared_ids if cand_by_id[i]["contract_pass"] > base_by_id[i]["contract_pass"])
    losses = sum(1 for i in shared_ids if cand_by_id[i]["contract_pass"] < base_by_id[i]["contract_pass"])
    ties = len(shared_ids) - wins - losses
    return {
        "shared_cases": len(shared_ids),
        "baseline_model": baseline.get("model"),
        "candidate_model": candidate.get("model"),
        "contract_wtl": {"wins": wins, "ties": ties, "losses": losses},
        "deltas": deltas,
        "markdown_table": "\n".join(md_lines),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoint", default="http://127.0.0.1:8000/v1/chat/completions")
    parser.add_argument("--model", default="eristem-history-coach")
    parser.add_argument("--split", default="closed_test", choices=("dev", "closed_test"))
    parser.add_argument("--data", type=Path, help="Optional direct path to a jsonl eval split (e.g. dev_sft.jsonl)")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--api-key", default="")
    parser.add_argument("--use-bridge-hints", action="store_true")
    parser.add_argument("--use-self-repair", action="store_true")
    parser.add_argument("--abstain-probes", type=int, default=0)
    parser.add_argument("--include-replies", action="store_true",
                        help="Store model replies in the private report for human review")
    parser.add_argument("--prompt-version", default="auto", choices=("auto", "v2", "v3", "v4", "v5"),
                        help="Prompt builder contract for curated dialogue splits (auto detects v3/v4/v5 packs)")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--compare", nargs=2, type=Path, metavar=("BASELINE_JSON", "CANDIDATE_JSON"))
    args = parser.parse_args()

    if args.compare:
        b_rep = json.loads(args.compare[0].read_text(encoding="utf-8"))
        c_rep = json.loads(args.compare[1].read_text(encoding="utf-8"))
        diff = compare_reports(b_rep, c_rep)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(diff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(diff["markdown_table"])
        print(json.dumps({k: v for k, v in diff.items() if k != "markdown_table"}, ensure_ascii=False, indent=2))
        return

    split_path = args.data or (DEFAULT_DIALOGUES_DIR / f"{args.split}.jsonl")
    report = evaluate_endpoint(
        endpoint=args.endpoint,
        model_name=args.model,
        split_path=split_path,
        api_key=args.api_key,
        limit=args.limit,
        use_bridge_hints=args.use_bridge_hints,
        use_self_repair=args.use_self_repair,
        abstain_probes=args.abstain_probes,
        include_replies=args.include_replies,
        prompt_version=args.prompt_version,
    )
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary_only = {k: v for k, v in report.items() if k != "per_item_results"}
    print(json.dumps(summary_only, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
