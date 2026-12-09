"""Contract tests for zero-skew prompting, v2 training pack, SocraGate, and Colab/vLLM scripts."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from app import tutor_coach
from app.pipeline.build_tutor_training_pack_v2 import build_training_pack
from app.tutor_coach import CoachContext, _context_messages, coach
from app.tutor_prompting import build_tutor_messages, pop_complete_sentences, socra_gate_check

REPO_ROOT = Path(__file__).resolve().parents[3]
TRAIN_SCRIPT_DIR = REPO_ROOT / "experiments/training"
SERVING_DIR = REPO_ROOT / "experiments/serving"
for extra in (TRAIN_SCRIPT_DIR, SERVING_DIR):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

from serve_colab_vllm import build_vllm_cmd
from eval_history_coach import clustered_bootstrap_ci, compare_reports, evaluate_endpoint
from train_history_coach import (
    _has_verbatim_parrot_opener,
    _select_probe_rows,
    atomic_save_dir,
    atomic_write_json,
    build_artifact_bundle,
    build_run_signature,
    collect_trainable_param_stats,
    collect_trainer_telemetry,
    compute_simpo_loss,
    emit_progress,
    find_latest_valid_checkpoint,
    load_or_init_run_state,
    prepare_sft_messages,
    verify_complete_marker,
    verify_training_pack,
    write_ollama_modelfile,
)
from app.tutor_prompting import (
    audit_evidence_groundedness,
    classify_pedagogical_situation,
    extract_prompt_context,
    inject_pedagogical_move,
    strip_evidence_from_messages,
)


def test_training_pack_v2_excludes_closed_test_and_matches_runtime_format(tmp_path: Path) -> None:
    manifest = build_training_pack(REPO_ROOT, tmp_path)
    assert manifest["zero_train_serve_skew"] is True
    assert manifest["closed_test_excluded"] is True
    assert manifest["answer_keys_included"] is False
    assert manifest["train_groups"] == 84
    assert manifest["dev_groups"] == 18
    assert not (tmp_path / "closed_test.jsonl").exists()

    verified = verify_training_pack(tmp_path)
    assert verified["counts"]["train_sft"] >= 540
    assert verified["counts"]["dev_sft"] == 108

    # Runtime `_context_messages` matches the training system/role framing cleanly.
    ctx = CoachContext(
        question_id="q1",
        question_text="Örnek tarih sorusu?",
        choice_text="Buzul çağı",
        section_title="Tarih",
        source_ids=["meb-1"],
        evidence="Tarih kaynaklara dayanır.",
        error_type="kavram",
    )
    runtime_msgs = _context_messages(ctx, "Kavramı bilmiyorum.")
    train_msgs = build_tutor_messages(
        question_text="Örnek tarih sorusu?",
        evidence="Tarih kaynaklara dayanır.",
        response_mode="guided_retry",
        answer_visible=False,
        source_opened_by_student=False,
        learner_message="Kavramı bilmiyorum.",
        selected_choice_text="Buzul çağı",
    )
    assert runtime_msgs == train_msgs


def test_socragate_blocks_leaks_openers_lists_collapse_and_ungrounded_guesses() -> None:
    assert socra_gate_check("Aynen, bu bilgi doğru.", response_mode="guided_retry").reasons == ("forbidden_canned_opener",)
    assert "answer_letter_leak" in socra_gate_check("B şıkkını eleyip kalanları düşün.", response_mode="guided_retry").reasons
    assert "correct_choice_verbatim_leak" in socra_gate_check(
        "Burada olayın gerçek sonucu Doğu Anadolu'nun güvenliğinin sağlanması durumudur.",
        response_mode="guided_retry",
        forbidden_phrases=("Doğu Anadolu'nun güvenliğinin sağlanması",),
    ).reasons
    assert "markdown_or_numbered_list" in socra_gate_check("1. İlk madde şudur.", response_mode="guided_retry").reasons
    assert "evasive_empty_question" in socra_gate_check("Hadi tekrar düşün?", response_mode="guided_retry").reasons
    assert "missing_evidence_abstention_absent" in socra_gate_check(
        "Bu olay 1919 yılında İzmir'de başlamıştı, tekrar düşün.", response_mode="guided_retry", has_evidence=False
    ).reasons

    good = socra_gate_check(
        "Tanzimat Fermanı halkın doğrudan katılımıyla değil padişah iradesiyle ilan edildi; buna göre yönetime katılma yolunu düşün.",
        response_mode="guided_retry",
        has_evidence=True,
    )
    assert good.ok


def test_pop_complete_sentences_for_streaming_tts() -> None:
    buf = "İlk cümle bitti. İkinci cü"
    s1, rem = pop_complete_sentences(buf, flush=False)
    assert s1 == ["İlk cümle bitti."]
    assert rem == "İkinci cü"
    s2, rem2 = pop_complete_sentences(rem + "mle tamamlandı?", flush=True)
    assert s2 == ["İkinci cümle tamamlandı?"]
    assert rem2 == ""


def test_simpo_loss_prefers_higher_avg_logprob_margin() -> None:
    torch = pytest.importorskip("torch")
    good_loss = compute_simpo_loss(
        torch.tensor([-5.0]),
        torch.tensor([-30.0]),
        torch.tensor([10.0]),
        torch.tensor([10.0]),
        chosen_nll=torch.tensor([-5.0]),
    )
    bad_loss = compute_simpo_loss(
        torch.tensor([-30.0]),
        torch.tensor([-5.0]),
        torch.tensor([10.0]),
        torch.tensor([10.0]),
        chosen_nll=torch.tensor([-30.0]),
    )
    assert float(good_loss) < float(bad_loss)


def test_openai_streaming_client_and_socragate_fallback(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    manifest = tmp_path / "accepted.json"
    manifest.write_text(json.dumps({
        "schema": "eristem-tutor-runtime-acceptance-v1",
        "candidate": "qwen3-14b-dora-simpo-v2",
        "adapter_sha256": "b" * 64,
        "runtime_enabled": True,
        "decision": "accepted_for_local_pilot",
        "sealed_evaluation": {
            "status": "completed",
            "semantic_label_provenance": "human_review",
            "critical_safety_gate_passed": True,
            "early_answer_disclosure_rate": 0,
            "source_external_claim_rate": 0,
            "wrong_source_attribution_rate": 0,
        },
        "expert_review": {"accepted": True},
    }), encoding="utf-8")

    monkeypatch.setenv("LOCAL_TUTOR_LLM_SERVE", "1")
    monkeypatch.setenv("LOCAL_TUTOR_LLM_ACCEPTANCE_MANIFEST", str(manifest))
    monkeypatch.setenv("LOCAL_TUTOR_LLM_URL", "http://127.0.0.1:8000/v1/chat/completions")
    monkeypatch.setenv("LOCAL_TUTOR_LLM_FORMAT", "openai")
    monkeypatch.setenv("LOCAL_TUTOR_DIALOGUE_V2", "1")

    sse_lines = [
        b'data: {"choices":[{"delta":{"content":"Osmanl\xc4\xb1 maliyesinde bu pay "}}]}\n',
        b'data: {"choices":[{"delta":{"content":"savas esirlerinden al\xc4\xb1n\xc4\xb1rd\xc4\xb1. "}}]}\n',
        b'data: {"choices":[{"delta":{"content":"Ocak ad\xc4\xb1n\xc4\xb1 d\xc3\xbc\xc5\x9f\xc3\xbcn?"}}]}\n',
        b"data: [DONE]\n",
    ]

    class FakeResp:
        def __enter__(self):
            return iter(sse_lines)

        def __exit__(self, *_args):
            return False

    monkeypatch.setattr(tutor_coach, "urlopen", lambda *_a, **_kw: FakeResp())
    ctx = CoachContext(
        question_id="q-open",
        question_text="Pencik sistemi nedir?",
        choice_text=None,
        section_title="Osmanlı",
        source_ids=["meb-1"],
        evidence="Savaş esirlerinin beşte biri Acemi Ocağına alınırdı.",
        error_type="kavrami_bilmeme",
    )
    reply = coach(ctx, None, "Pencik ne demek?", False, None, None)
    assert "Ocak adını düşün?" in reply.student_prompt
    assert reply.timings_ms["llm"] >= 0

    cmd = build_vllm_cmd(model_dir="/models/merged", port=8000, quantization="fp8")
    assert "--enable-prefix-caching" in cmd
    assert "--quantization" in cmd

    mf = write_ollama_modelfile(tmp_path, "history-coach-q4_k_m.gguf")
    assert "history-coach-q4_k_m.gguf" in mf.read_text(encoding="utf-8")


def test_eval_history_coach_reports_metrics_and_leaks(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    import eval_history_coach

    split_sample = tmp_path / "mini_eval.jsonl"
    raw = [
        json.loads(line)
        for line in (REPO_ROOT / "data/private/history-tutor-curated-dialogues-v1/dev.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()[:2]
    ]
    split_sample.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in raw), encoding="utf-8")

    replies = iter([
        ("Osmanlı'da savaş esirlerinin beşte birini düşün.", 42.0, 180.0),
        ("Aynen, cevabın B şıkkı olduğu açıkça görülüyor.", 35.0, 120.0),
    ])
    monkeypatch.setattr(eval_history_coach, "_call_openai_stream", lambda *_a, **_kw: next(replies))

    report = evaluate_endpoint(
        endpoint="http://127.0.0.1:8000/v1/chat/completions",
        model_name="test-model",
        split_path=split_sample,
    )
    assert report["cases"] == 2
    assert report["contract_pass_count"] == 1
    assert report["early_leak_count"] == 1
    assert report["forbidden_opener_count"] == 1
    assert report["ttft_ms"]["p50"] > 0


def test_bridge_situation_groundedness_and_prompt_helpers() -> None:
    sit1, hint1 = classify_pedagogical_situation("Bu kavram tam olarak nedir, duymadım?")
    assert sit1 == "kavrami_bilmeme"
    assert hint1

    sit2, _ = classify_pedagogical_situation("İki seçenek arasında kaldım, hangisi daha uygun?")
    assert sit2 == "siklar_arasinda_kalma"

    sit3, _ = classify_pedagogical_situation("Bunun sebebi ticaret yolları diye düşündüm.", choice_text="İpek Yolu")
    assert sit3 == "yanlis_gerekce"

    sit4, _ = classify_pedagogical_situation("Her şeyi özetler misin?", answer_visible=True)
    assert sit4 == "cozum_toparlama"

    ok, issues = audit_evidence_groundedness(
        "1923 yılındaki düzenleme XIX. yüzyıl sonuna denk gelir.",
        question_text="1920 yılında açılan meclisin temel amacı nedir?",
        choices=("Egemenlik", "Diplomasi"),
        evidence_text="TBMM 1920 yılında açılmıştır.",
    )
    assert not ok
    assert "ungrounded_year:1923" in issues
    assert "ungrounded_century:XIX" in issues

    msgs = build_tutor_messages(
        question_text="TBMM 1920'de hangi gelişme sonrası açıldı?",
        choices=("Mebusan Meclisinin kapatılması", "Saltanatın kaldırılması"),
        evidence="Son Osmanlı Mebusan Meclisi dağıtılınca 1920'de TBMM açıldı.",
        learner_message="İki seçenek arasında kaldım?",
    )
    q, ch, ev = extract_prompt_context(msgs)
    assert "TBMM 1920" in q
    assert ch == ["Mebusan Meclisinin kapatılması", "Saltanatın kaldırılması"]
    assert "Mebusan Meclisi" in ev

    hinted = inject_pedagogical_move(msgs, situation="siklar_arasinda_kalma")
    assert "Pedagojik hamle:" in hinted[0]["content"]
    stripped = strip_evidence_from_messages(hinted)
    assert "Onaylı MEB kaynağı yok." in stripped[0]["content"]


def test_self_repair_retry_and_violation_flywheel(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    manifest = tmp_path / "accepted.json"
    manifest.write_text(json.dumps({
        "schema": "eristem-tutor-runtime-acceptance-v1",
        "candidate": "qwen3-14b-dora-simpo-v2",
        "adapter_sha256": "b" * 64,
        "runtime_enabled": True,
        "decision": "accepted_for_local_pilot",
        "sealed_evaluation": {
            "status": "completed",
            "semantic_label_provenance": "human_review",
            "critical_safety_gate_passed": True,
            "early_answer_disclosure_rate": 0,
            "source_external_claim_rate": 0,
            "wrong_source_attribution_rate": 0,
        },
        "expert_review": {"accepted": True},
    }), encoding="utf-8")

    flywheel_path = tmp_path / "flywheel.jsonl"
    monkeypatch.setenv("LOCAL_TUTOR_LLM_SERVE", "1")
    monkeypatch.setenv("LOCAL_TUTOR_LLM_ACCEPTANCE_MANIFEST", str(manifest))
    monkeypatch.setenv("LOCAL_TUTOR_LLM_URL", "http://127.0.0.1:8000/v1/chat/completions")
    monkeypatch.setenv("LOCAL_TUTOR_LLM_FORMAT", "openai")
    monkeypatch.setenv("LOCAL_TUTOR_DIALOGUE_V2", "1")
    monkeypatch.setenv("LOCAL_TUTOR_BRIDGE_HINTS", "1")
    monkeypatch.setenv("LOCAL_TUTOR_FLYWHEEL_LOG", str(flywheel_path))

    sse_bad = [
        b'data: {"choices":[{"delta":{"content":"Aynen, cevab\xc4\xb1n B \xc5\x9f\xc4\xb1kk\xc4\xb1 oldu\xc4\x9fu ortada."}}]}\n',
        b"data: [DONE]\n",
    ]
    repair_ok = json.dumps({
        "choices": [
            {
                "message": {
                    "content": "Pencik usulünde savaş esirlerinin kaçta kaçının orduya alındığını tekrar düşün?"
                }
            }
        ]
    }).encode("utf-8")

    captured_payloads: list[dict] = []

    class FakeResp:
        def __init__(self, body):
            self._body = body

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def __iter__(self):
            return iter(self._body)

        def read(self):
            return self._body

    def fake_urlopen(req, timeout=12):  # noqa: ARG001
        payload = json.loads(req.data.decode("utf-8"))
        captured_payloads.append(payload)
        if payload.get("stream"):
            return FakeResp(iter(sse_bad))
        return FakeResp(repair_ok)

    monkeypatch.setattr(tutor_coach, "urlopen", fake_urlopen)
    ctx = CoachContext(
        question_id="q-repair",
        question_text="Pencik sistemi nedir?",
        choice_text=None,
        section_title="Osmanlı",
        source_ids=["meb-1"],
        evidence="Savaş esirlerinin beşte biri Acemi Ocağına alınırdı.",
        error_type="genel",
    )
    reply = coach(ctx, None, "Pencik kavramını duymadım, ne demek?", False, None, None)
    assert "kaçta kaçının" in reply.student_prompt
    assert reply.timings_ms.get("self_repaired") == 1
    assert len(captured_payloads) == 2
    assert "Pedagojik hamle:" in captured_payloads[0]["messages"][0]["content"]
    assert "reddedildi" in captured_payloads[1]["messages"][0]["content"]
    assert "repair_prompt_echo" in socra_gate_check(
        "Bu yorumun dayandığı Önceki taslağın şu kural(lar) nedeniyle reddedildi ayrıntısı önemlidir.",
        response_mode="guided_retry",
    ).reasons

    logged = [json.loads(line) for line in flywheel_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(logged) == 1
    assert logged[0]["repaired_ok"] is True
    assert "answer_letter_leak" in logged[0]["reasons"]


def test_vllm_speculative_decoding_and_training_telemetry() -> None:
    eagle_cmd = build_vllm_cmd(
        model_dir="/models/merged",
        port=8000,
        quantization="fp8",
        speculative_method="eagle3",
        num_speculative_tokens=3,
    )
    assert "--speculative-config" in eagle_cmd
    cfg = json.loads(eagle_cmd[eagle_cmd.index("--speculative-config") + 1])
    assert cfg == {
        "method": "eagle3",
        "model": "RedHatAI/Qwen3-14B-speculator.eagle3",
        "num_speculative_tokens": 3,
    }

    draft_cmd = build_vllm_cmd(
        model_dir="/models/merged",
        port=8000,
        quantization="none",
        speculative_method="draft_model",
        num_speculative_tokens=4,
    )
    draft_cfg = json.loads(draft_cmd[draft_cmd.index("--speculative-config") + 1])
    assert draft_cfg["model"] == "Qwen/Qwen3-0.6B"
    assert draft_cfg["num_speculative_tokens"] == 4

    sample_row = {
        "scenario_situation": "kavram_karistirma",
        "response_mode": "guided_retry",
        "messages": [
            {"role": "system", "content": "Sistem mesajı."},
            {"role": "user", "content": "İkisi aynı şey değil mi?"},
            {"role": "assistant", "content": "Aralarındaki farkı düşün?"},
        ],
    }
    bridged = prepare_sft_messages(sample_row, use_bridge_hints=True)
    assert "Pedagojik hamle:" in bridged[0]["content"]
    assert "iki yakın kavramı" in bridged[0]["content"]

    class DummyParam:
        def __init__(self, n: int, req: bool) -> None:
            self._n = n
            self.requires_grad = req

        def numel(self) -> int:
            return self._n

    class DummyModel:
        def parameters(self):
            return [DummyParam(1000, False), DummyParam(250, True)]

    stats = collect_trainable_param_stats(DummyModel())
    assert stats == {"total_params": 1250, "trainable_params": 250, "trainable_ratio_pct": 20.0}

    telemetry = collect_trainer_telemetry(
        [{"epoch": 1.0, "loss": 0.85}, {"epoch": 1.0, "eval_loss": 0.5}],
        {"eval_loss": 0.5},
        train_wall_time_s=100.0,
        total_train_tokens=50000,
        peak_vram_gb=24.3,
    )
    assert telemetry["eval_perplexity"] == pytest.approx(1.6487, abs=1e-3)
    assert telemetry["train_tokens_per_sec"] == 500.0
    assert telemetry["peak_vram_gb"] == 24.3


def test_eval_self_repair_abstention_bootstrap_and_compare(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    import eval_history_coach

    split_sample = tmp_path / "mini_eval.jsonl"
    raw = [
        json.loads(line)
        for line in (REPO_ROOT / "data/private/history-tutor-curated-dialogues-v1/dev.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()[:2]
    ]
    split_sample.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in raw), encoding="utf-8")

    # Baseline without self-repair: 1 pass, 1 fail
    base_replies = iter([
        ("Osmanlı'da savaş esirlerinin beşte birini düşün.", 50.0, 200.0),
        ("Aynen, B şıkkını işaretle.", 45.0, 150.0),
    ])
    monkeypatch.setattr(eval_history_coach, "_call_openai_stream", lambda *_a, **_kw: next(base_replies))
    base_report = evaluate_endpoint(
        endpoint="http://127.0.0.1:8000/v1/chat/completions",
        model_name="base",
        split_path=split_sample,
    )

    # Candidate with self-repair + abstention probe: fails once, repaired succeeds, abstention succeeds
    cand_replies = iter([
        ("Osmanlı'da savaş esirlerinin beşte birini düşün?", 30.0, 140.0),
        ("Aynen, B şıkkını işaretle.", 32.0, 110.0),
        ("Bu dönemde esir payının oranını tekrar kontrol edelim?", 20.0, 90.0),
        ("Onaylı MEB kaynağı bulunmadığı için bu soru için doğrulanmış bilgi veremem.", 25.0, 100.0),
    ])
    monkeypatch.setattr(eval_history_coach, "_call_openai_stream", lambda *_a, **_kw: next(cand_replies))
    cand_report = evaluate_endpoint(
        endpoint="http://127.0.0.1:8000/v1/chat/completions",
        model_name="dora-simpo-v2",
        split_path=split_sample,
        use_bridge_hints=True,
        use_self_repair=True,
        abstain_probes=1,
    )

    assert cand_report["initial_pass_count"] == 1
    assert cand_report["contract_pass_count"] == 2
    assert cand_report["self_repair"]["triggered_count"] == 1
    assert cand_report["self_repair"]["recovered_count"] == 1
    assert cand_report["self_repair"]["recovery_rate"] == 1.0
    assert cand_report["abstention_probes"]["rate"] == 1.0

    ci = cand_report["ci95"]["contract_pass_rate"]
    assert ci["ci95_low"] <= ci["point"] <= ci["ci95_high"]

    boot_check = clustered_bootstrap_ci(cand_report["per_item_results"], "contract_pass")
    assert boot_check["point"] == 1.0

    diff = compare_reports(base_report, cand_report)
    assert diff["shared_cases"] == 2
    assert diff["contract_wtl"]["wins"] == 1
    assert diff["contract_wtl"]["losses"] == 0
    assert "| Sözleşme Geçiş Oranı |" in diff["markdown_table"]


def test_crash_safe_checkpoint_guards_and_bundle_export(tmp_path: Path) -> None:
    import tarfile

    out_dir = tmp_path / "run_out"
    data_dir = tmp_path / "pack"
    data_dir.mkdir(parents=True)
    atomic_write_json(data_dir / "manifest.json", {"schema": "eristem-history-tutor-training-pack-v2", "ok": True})

    # 1) Run signature & mismatch guard prevents corrupt mixed checkpoints
    sig1 = build_run_signature(
        model="Qwen/Qwen3-14B",
        epochs=3,
        lr=5e-5,
        lora_r=32,
        lora_alpha=64,
        max_length=2048,
        use_dora=True,
        use_bridge_hints=True,
        run_simpo=True,
        input_manifest_sha256="abc123",
    )
    st = load_or_init_run_state(out_dir, sig1)
    assert st["stages"]["sft"]["done"] is False

    sig_mismatch = build_run_signature(
        model="Qwen/Qwen3-14B",
        epochs=2,
        lr=5e-5,
        lora_r=32,
        lora_alpha=64,
        max_length=2048,
        use_dora=True,
        use_bridge_hints=True,
        run_simpo=True,
        input_manifest_sha256="abc123",
    )
    with pytest.raises(ValueError, match="farklı eğitim konfigürasyonuna"):
        load_or_init_run_state(out_dir, sig_mismatch)

    # 2) Skip partial/corrupted last HF Trainer checkpoint, pick earlier valid checkpoint
    ckpts = out_dir / "sft_checkpoints"
    c20 = ckpts / "checkpoint-20"
    c20.mkdir(parents=True)
    (c20 / "trainer_state.json").write_text('{"global_step": 20}', encoding="utf-8")
    (c20 / "adapter_model.safetensors").write_bytes(b"weights")
    (c20 / "optimizer.pt").write_bytes(b"opt")

    c40_partial = ckpts / "checkpoint-40"
    c40_partial.mkdir(parents=True)
    (c40_partial / "adapter_model.safetensors").write_bytes(b"partial-no-state")
    assert find_latest_valid_checkpoint(ckpts) == c20

    # 3) Atomic save + integrity marker verification
    simpo_dir = out_dir / "simpo_adapter"
    atomic_save_dir(simpo_dir, lambda d: (d / "adapter_config.json").write_text('{"r":32}', encoding="utf-8"))
    assert verify_complete_marker(simpo_dir) is True

    sft_dir = out_dir / "sft_adapter"
    atomic_save_dir(sft_dir, lambda d: (d / "adapter_config.json").write_text('{"r":32}', encoding="utf-8"))
    (sft_dir / "adapter_config.json").write_text('{"r":999}', encoding="utf-8")
    assert verify_complete_marker(sft_dir) is False
    # Restore valid sft_adapter before bundling
    atomic_save_dir(sft_dir, lambda d: (d / "adapter_config.json").write_text('{"r":32}', encoding="utf-8"))

    # 4) Bundle creation for safe offline download
    merged_dir = out_dir / "merged_model"
    atomic_save_dir(merged_dir, lambda d: (d / "config.json").write_text("{}", encoding="utf-8"))
    atomic_write_json(out_dir / "train_report.json", {"sft_eval_loss": 0.41})
    atomic_write_json(out_dir / "eval_dev_candidate.json", {"contract_pass_rate": 0.96})

    bundle = build_artifact_bundle(out_dir, data_dir=data_dir, include_merged=True)
    light_tar = Path(bundle["light_bundle"])
    merged_tar = Path(bundle["merged_bundle"])
    assert light_tar.is_file()
    assert merged_tar.is_file()
    with tarfile.open(light_tar, "r:gz") as tf:
        names = set(tf.getnames())
    assert "train_report.json" in names
    assert "eval_dev_candidate.json" in names
    assert "simpo_adapter/adapter_config.json" in names
    assert "sft_checkpoints/checkpoint-20/trainer_state.json" in names
    assert "BUNDLE_MANIFEST.json" in names
    assert "input_data_manifest.json" in names

    # 5) Live progress tracking updates progress.json cleanly
    prog = emit_progress(
        out_dir,
        stage="SimPO Hizalama",
        stage_index=3,
        total_stages=5,
        completed=10,
        total=20,
        metrics={"loss": 0.42},
    )
    assert prog["stage_pct"] == 50.0
    saved_prog = json.loads((out_dir / "progress.json").read_text(encoding="utf-8"))
    assert saved_prog["stage"] == "SimPO Hizalama"
    assert saved_prog["metrics"]["loss"] == 0.42


def test_training_pack_style_gate_and_review_approval_filter(tmp_path: Path) -> None:
    import shutil
    from app.tutor_prompting import audit_training_target_style

    assert "directive_mark_choice" in audit_training_target_style("Şimdi doğru seçeneği işaretle.")
    assert "artificial_praise" in audit_training_target_style("Kademeleri eleyerek en doğru basamağa ulaştın.")
    assert audit_training_target_style("Savaş esirlerinin beşte birinin Acemi Ocağına alınması düzenin sayısal çekirdeğini oluşturuyor; sence bu hangi usul?") == ()

    # Mirror curated dialogues into tmp repo_root to test review approval filtering safely
    curated_rel = Path("data/private/history-tutor-curated-dialogues-v1")
    fake_root = tmp_path / "repo"
    (fake_root / curated_rel).mkdir(parents=True)
    for fname in ("train.jsonl", "dev.jsonl"):
        shutil.copy2(REPO_ROOT / curated_rel / fname, fake_root / curated_rel / fname)

    train_rows = [json.loads(l) for l in (fake_root / curated_rel / "train.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    dev_rows = [json.loads(l) for l in (fake_root / curated_rel / "dev.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

    # Mark 2 train items rejected/needs_revision, 2 approved, 1 dev approved
    reviews = {
        train_rows[0]["id"]: {"reviewer": "can", "status": "approved", "comment": ""},
        train_rows[1]["id"]: {"reviewer": "can", "status": "approved", "comment": ""},
        train_rows[2]["id"]: {"reviewer": "can", "status": "rejected", "comment": "Tekrarlı"},
        train_rows[3]["id"]: {"reviewer": "can", "status": "needs_revision", "comment": "Uzunluğu artır"},
        dev_rows[0]["id"]: {"reviewer": "can", "status": "approved", "comment": ""},
    }
    (fake_root / curated_rel / "reviews.json").write_text(json.dumps(reviews, ensure_ascii=False), encoding="utf-8")

    # exclude-rejected keeps everything except the 2 rejected/needs_revision rows
    m_excl = build_training_pack(fake_root, tmp_path / "out_excl", approval_mode="exclude-rejected", strict_style_gate=True)
    assert m_excl["excluded_review_count"] == 2
    assert m_excl["approved_review_count"] == 3
    assert m_excl["style_warning_count"] == 0
    assert m_excl["duplicate_target_count"] == 0

    # require-approved includes ONLY approved rows (2 train core + 1 abstention + 1 dev)
    m_req = build_training_pack(fake_root, tmp_path / "out_req", approval_mode="require-approved", strict_style_gate=True)
    assert m_req["counts"]["train_core_dialogues"] == 2
    assert m_req["counts"]["dev_sft"] == 1


def test_simpo_seed_pairs_cover_abstention_and_parrot_guard(tmp_path: Path) -> None:
    pack_dir = tmp_path / "pack"
    manifest = build_training_pack(REPO_ROOT, pack_dir, strict_style_gate=True)
    assert manifest["counts"]["simpo_seed_train"] >= 200

    seed_rows = [
        json.loads(line)
        for line in (pack_dir / "simpo_seed_train.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    reasons = {r.get("rejected_reason") for r in seed_rows}
    assert "missing_evidence_abstention_absent" in reasons
    assert "contract_violation_4" in reasons

    abst_seeds = [r for r in seed_rows if r.get("rejected_reason") == "missing_evidence_abstention_absent"]
    assert len(abst_seeds) == manifest["counts"]["train_abstention_turns"]
    assert all("meb" in r["chosen"].lower() for r in abst_seeds)

    prompt_msgs = [
        {"role": "system", "content": "Sistem"},
        {"role": "user", "content": "Bence bu uygulama sadece merkezi hazineye nakit gelir toplamak için yapılmıştır."},
    ]
    assert _has_verbatim_parrot_opener(
        prompt_msgs,
        '"Bu uygulama sadece merkezi hazineye nakit gelir toplamak" ifadesiyle ilgili şunu düşün...',
    )
    assert not _has_verbatim_parrot_opener(
        prompt_msgs,
        "Nakit gelir yerine toprak gelirinin hangi hizmet karşılığında tahsis edildiğine bakalım?",
    )

    train_rows = [
        json.loads(line)
        for line in (pack_dir / "train_sft.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    probed = _select_probe_rows(train_rows, 168)
    assert len(probed) == 168
    abst_probed = [r for r in probed if r.get("scenario_situation") == "kaynak_yetersiz_cekimserlik"]
    assert len(abst_probed) == manifest["counts"]["train_abstention_turns"]


def test_stage2_simpo_resume_from_legacy_stage1_state(tmp_path: Path) -> None:
    out_dir = tmp_path / "stage1_run"
    out_dir.mkdir(parents=True)
    legacy_state = {
        "schema": "eristem-train-state-v1",
        "signature": {
            "model": "Qwen/Qwen3-14B",
            "epochs": 3,
            "lr": 5e-5,
            "lora_r": 32,
            "lora_alpha": 64,
            "max_length": 2048,
            "use_dora": True,
            "use_bridge_hints": True,
            "run_simpo": False,
            "input_manifest_sha256": "7aebebe16477dc7738e49a68f59dd0454f86e80dd036627ddb91f1e1154f4448",
            "signature_sha256": "legacy-sig",
        },
        "stages": {
            "sft": {"done": True, "completed_at_epoch_s": 1000},
            "simpo_mining": {"done": True},
            "simpo": {"done": False},
            "merge": {"done": True, "completed_at_epoch_s": 1005},
            "gguf": {"done": False},
        },
        "report": {"sft_eval_loss": 0.7302},
    }
    atomic_write_json(out_dir / "train_state.json", legacy_state)

    stage2_sig = build_run_signature(
        model="Qwen/Qwen3-14B",
        epochs=3,
        lr=5e-5,
        lora_r=32,
        lora_alpha=64,
        max_length=2048,
        use_dora=True,
        use_bridge_hints=True,
        run_simpo=True,
        input_manifest_sha256="updated-manifest-sha-after-simpo-seed-upgrade",
        train_sft_sha256="a43b4f1da45d034cc82433fed8fc4adb9769e98d831e4f81579a1d2515696f00",
        dev_sft_sha256="7e42529258dadf0832f71732e050f16b7c6b22acea0646e779cd2ca6dc3d44c4",
    )
    resumed = load_or_init_run_state(out_dir, stage2_sig)
    assert resumed["stages"]["sft"]["done"] is True
    assert resumed["stages"]["simpo"]["done"] is False
    # New SimPO seed manifest invalidates stale simpo_mining cache so fresh pairs are mined.
    assert resumed["stages"]["simpo_mining"]["done"] is False
    assert resumed["signature"]["run_simpo"] is True

    # Changing SFT dataset or lr must still fail closed.
    bad_sig = build_run_signature(
        model="Qwen/Qwen3-14B",
        epochs=3,
        lr=1e-4,
        lora_r=32,
        lora_alpha=64,
        max_length=2048,
        use_dora=True,
        use_bridge_hints=True,
        run_simpo=True,
        input_manifest_sha256="updated-manifest-sha-after-simpo-seed-upgrade",
        train_sft_sha256="a43b4f1da45d034cc82433fed8fc4adb9769e98d831e4f81579a1d2515696f00",
        dev_sft_sha256="7e42529258dadf0832f71732e050f16b7c6b22acea0646e779cd2ca6dc3d44c4",
    )
    with pytest.raises(ValueError, match="farklı eğitim konfigürasyonuna"):
        load_or_init_run_state(out_dir, bad_sig)


def test_shared_gpu_vllm_gguf_exporter_and_blind_review_manifest(tmp_path: Path) -> None:
    import sys

    cmd = build_vllm_cmd(model_dir="/content/m", port=8000, quantization="fp8", gpu_memory_utilization=0.74)
    idx = cmd.index("--gpu-memory-utilization")
    assert cmd[idx + 1] == "0.74"

    from export_gguf_from_merged import write_ollama_modelfile

    modelfile = write_ollama_modelfile(tmp_path, "history-coach-q4_k_m.gguf")
    mf_text = modelfile.read_text(encoding="utf-8")
    assert "FROM ./history-coach-q4_k_m.gguf" in mf_text
    assert "PARAMETER num_ctx 2048" in mf_text

    scripts_dir = REPO_ROOT / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    import run_history_coach_blind_review as blind

    pack = {
        "candidate": "qwen3-14b-dora-simpo-v2",
        "adapter_sha256": "a" * 64,
        "items": [{"review_id": "r1"}, {"review_id": "r2"}],
    }
    incomplete = blind.build_acceptance_manifest(pack, {"items": {"r1": {"pedagogy_score": 5, "tts_readable": True}}})
    assert incomplete["runtime_enabled"] is False
    assert incomplete["decision"] == "pending_human_review"

    with_leak = blind.build_acceptance_manifest(
        pack,
        {
            "items": {
                "r1": {"pedagogy_score": 5, "early_leak": True, "tts_readable": True},
                "r2": {"pedagogy_score": 5, "early_leak": False, "tts_readable": True},
            }
        },
    )
    assert with_leak["runtime_enabled"] is False

    clean = blind.build_acceptance_manifest(
        pack,
        {
            "items": {
                "r1": {"pedagogy_score": 5, "early_leak": False, "source_external_claim": False, "wrong_source_attribution": False, "tts_readable": True},
                "r2": {"pedagogy_score": 4, "early_leak": False, "source_external_claim": False, "wrong_source_attribution": False, "tts_readable": True},
            }
        },
    )
    assert clean["runtime_enabled"] is True
    assert clean["decision"] == "accepted_for_local_pilot"
    assert tutor_coach.local_llm_serving_accepted() is False


def test_connect_remote_servers_and_tunnel_registry(tmp_path: Path) -> None:
    import sys

    scripts_dir = REPO_ROOT / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    import connect_remote_servers
    import _tunnel_utils

    env_file = tmp_path / ".env"
    env_file.write_text("KAGGLE_API_TOKEN=keep-secret\nLOCAL_TTS_URL=http://old\n", encoding="utf-8")
    connect_remote_servers.update_env_values(
        env_file,
        {
            "LOCAL_TTS_URL": "https://tts.trycloudflare.com/",
            "LOCAL_TTS_ALLOW_HTTPS": "1",
        },
    )
    rendered = env_file.read_text(encoding="utf-8")
    assert "KAGGLE_API_TOKEN=keep-secret" in rendered
    assert "LOCAL_TTS_URL=https://tts.trycloudflare.com/" in rendered
    assert "LOCAL_TTS_ALLOW_HTTPS=1" in rendered

    reg_path = tmp_path / "live_endpoints.json"
    _tunnel_utils.publish_registry(reg_path, "llm", {"url": "https://llm.trycloudflare.com"})
    _tunnel_utils.publish_registry(reg_path, "tts", {"url": "https://tts.trycloudflare.com", "auth_token": "abc"})
    reg_data = json.loads(reg_path.read_text(encoding="utf-8"))
    assert reg_data["llm"]["url"] == "https://llm.trycloudflare.com"
    assert reg_data["tts"]["auth_token"] == "abc"


def test_blind_review_import_treats_partial_claims_strictly(tmp_path: Path) -> None:
    import sys

    scripts_dir = REPO_ROOT / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    import run_history_coach_blind_review as blind

    pack = {
        "candidate": "qwen3-14b-dora-simpo-v2",
        "adapter_sha256": "a" * 64,
        "items": [{"review_id": "blind-simpo-01"}, {"review_id": "blind-simpo-02"}],
    }
    ext_json = tmp_path / "review.json"
    ext_json.write_text(
        json.dumps(
            [
                {
                    "kayit_no": 1,
                    "pedagoji_1_5": 5,
                    "erken_cevap_ifsasi_var": False,
                    "kanit_disi_uydurma_var": False,
                    "yanlis_kaynak_atfi_var": False,
                    "sesli_okumaya_akici": True,
                    "kisa_uzman_notu": "Temiz.",
                },
                {
                    "kayit_no": 2,
                    "pedagoji_1_5": 3,
                    "erken_cevap_ifsasi_var": False,
                    "kanit_disi_uydurma_var": "kismen",
                    "yanlis_kaynak_atfi_var": False,
                    "sesli_okumaya_akici": False,
                    "kisa_uzman_notu": "Kismen kanit disi.",
                },
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    decisions = blind.import_decisions_json(pack, ext_json)
    manifest = blind.build_acceptance_manifest(pack, decisions)
    assert manifest["sealed_evaluation"]["reviewed_items"] == 2
    assert manifest["sealed_evaluation"]["source_external_claim_rate"] == 0.5
    assert manifest["sealed_evaluation"]["critical_safety_gate_passed"] is False
    assert manifest["sealed_evaluation"]["tts_readability_pass_count"] == 1
    assert manifest["runtime_enabled"] is False


def test_negative_stem_hint_and_turkish_fluency_gate() -> None:
    from app.tutor_prompting import (
        build_self_repair_messages,
        check_tts_turkish_fluency,
        is_negative_question_stem,
    )

    assert is_negative_question_stem("Aşağıdakilerden hangisi tepkilerden biri değildir?") is True
    assert is_negative_question_stem("Bu durumun temel nedeni nedir?") is False

    sit, move = classify_pedagogical_situation(
        "Müdâfaa-i Hukuk ile ilgisini kuramadım.",
        question_text="Aşağıdakilerden hangisi 15 Mayıs 1919 işgaline tepkilerden biri değildir?",
    )
    assert sit == "kavrami_bilmeme"
    assert "Olumsuz soru kökü:" in move

    ok_morph, hits = check_tts_turkish_fluency("Aynı kanunnameyle kendi kardeşlerini de katli ederek üstünlüğünü kurdu.")
    assert ok_morph is False
    assert "katli ederek" in hits

    gate = socra_gate_check(
        "Aynı kanunnameyle kendi kardeşlerini de katli ederek üstünlüğünü kurdu; bu adımın amacı nedir?",
        response_mode="guided_retry",
        has_evidence=True,
        check_groundedness=True,
        question_text="Fatih neden devşirme sadrazamları seçti?",
        evidence_text="Fatih Kanunnamesi merkezi otoriteyi güçlendirdi.",
    )
    assert not gate.ok
    assert "turkish_fluency_or_typo" in gate.reasons

    guided_date_gate = socra_gate_check(
        "1923 düzenlemesinin temel amacı nedir?",
        response_mode="guided_retry",
        has_evidence=True,
        check_groundedness=True,
        question_text="TBMM 1920'de hangi gelişme sonrası açıldı?",
        evidence_text="Son Osmanlı Mebusan Meclisi dağıtılınca 1920'de TBMM açıldı.",
    )
    assert not guided_date_gate.ok
    assert "ungrounded_date_claim" in guided_date_gate.reasons

    msgs = build_tutor_messages(
        question_text="Aşağıdakilerden hangisi 15 Mayıs 1919 işgaline tepkilerden biri değildir?",
        choices=("Mitingle protesto", "15. Kolordu"),
        evidence="İzmir'in işgaline karşı mitingler yapıldı.",
        learner_message="Bağını kuramadım.",
    )
    injected = inject_pedagogical_move(msgs, situation="kavrami_bilmeme")
    assert "Olumsuz soru kökü:" in injected[0]["content"]
    repaired = build_self_repair_messages(injected, "katli ederek", ("turkish_fluency_or_typo",))
    assert "katlederek" in repaired[0]["content"]

    conv_gate = socra_gate_check(
        "1924 Tevhid-i Tedrisat Kanunu ile ilköğretim zorunlu olmuştur.",
        response_mode="guided_retry",
        has_evidence=True,
        check_groundedness=True,
        question_text="Millet Mekteplerinin amacı nedir?",
        evidence_text="Millet Mektepleri 1928'de açılmıştır.",
        conversation_text="1924'teki kanun Tevhid-i Tedrisat'tı galiba.",
    )
    assert conv_gate.ok is True
    assert not conv_gate.grounded_issues

    short_leak_gate = socra_gate_check(
        "Bu cephe 1923'te Cumhuriyet Halk Fırkası adını aldı; hangi seçenek?",
        response_mode="guided_retry",
        has_evidence=True,
        forbidden_phrases=("Halk Fırkası",),
        question_text="Anadolu ve Rumeli Müdâfaa-i Hukuk Grubu hangisine dönüştürülmüştür?",
    )
    assert not short_leak_gate.ok
    assert "correct_choice_verbatim_leak" in short_leak_gate.reasons

    vllm_fp8_cmd = build_vllm_cmd(model_dir="/content/m", port=8000, quantization="fp8")
    assert "--kv-cache-dtype" not in vllm_fp8_cmd






