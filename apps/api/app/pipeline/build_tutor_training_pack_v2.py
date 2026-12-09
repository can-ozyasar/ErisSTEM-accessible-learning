"""Build the zero-skew Colab/Kaggle training pack (SFT + SimPO seed + abstention) keeping closed_test local."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from ..tutor_prompting import audit_training_target_style, build_tutor_messages, socra_gate_check

SCHEMA = "eristem-history-tutor-training-pack-v2"
CURATED_DIALOGUES_REL = Path("data/private/history-tutor-curated-dialogues-v1")
DEFAULT_OUT_REL = Path("data/private/history-tutor-training-pack-v2")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _extract_topic_focus(question_text: str) -> str:
    """Extract a short, answer-safe historical noun phrase from the visible question stem."""
    quoted = re.search(r"['\"“”]([A-ZÇĞİÖŞÜ][^'\"“”]{3,36})['\"“”]", question_text or "")
    if quoted:
        return quoted.group(1).strip()
    proper = re.findall(r"\b(?:[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}(?:\s+[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}){0,2})\b", question_text or "")
    skip = {"Aşağıdaki", "Yukarıdaki", "Buna", "Bu", "Verilen", "Osmanlı", "Türk", "Tarih", "Hangi", "Yukarıda"}
    for cand in proper:
        if cand not in skip and len(cand) >= 5:
            return cand
    words = [w.strip(".,:;?!()\"'") for w in (question_text or "").split()]
    cleaned = [w for w in words if len(w) >= 4][:3]
    return " ".join(cleaned) if cleaned else "soru kökündeki tarihsel gelişme"


def _abstention_rows(train_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Create 42 unique train-only source-missing abstention turns anchored to each question stem."""
    seen_qids: set[str] = set()
    rows: list[dict[str, Any]] = []
    openings = (
        "Bu soruya ait onaylı MEB kaynak alıntısı şu anda önümde yer almıyor; kaynak dışı tahmin yürütmek doğru olmaz.",
        "Elimde bu başlıkla ilgili doğrulanmış bir MEB ders kitabı metni bulunmuyor, bu yüzden kesin bir hüküm kurmayayım.",
        "Şu an bu sorunun kanıt kartında onaylı MEB kaynağı tanımlı değil; ezbere yorum yapmadan ilerleyelim.",
        "Bu konu için elimde teyitli MEB kaynak pasajı yok; doğrulanmayan bir bilgiyi varmış gibi paylaşamam.",
        "İlgili soruda kullanabileceğim onaylı MEB kanıtı şu an eksik göründüğünden tahmine dayalı yönlendirme yapmayacağım.",
        "Burada dayanabileceğim doğrulanmış bir MEB kaynak metni bulunmadığı için bilgi uydurmadan sorunun kendi verisine dönelim.",
        "Bu adım için elimde onaylı MEB alıntısı görünmüyor; kaynak dışı genelleme yapmak seni yanıltabilir.",
    )
    prompts = (
        "Soru kökündeki '{focus}' bağlamını kendi cümlenle bir kez özetlersen sadece soru metnindeki ipuçlarını ayrıştırabiliriz; sende ilk hangi dönem çağrışımı oluştu?",
        "Yalnızca sorunun kendi ifadelerine bakarak '{focus}' konusunun hangi temel soruna değindiğini söyleyebilir misin?",
        "Kanıt metni olmadan yorum yapmayalım; seçenekleri soru kökündeki '{focus}' ölçütüne göre karşılaştırdığında sence hangileri birbirinden ayrılıyor?",
        "Mevcut soru cümlesindeki '{focus}' vurgusunu düşünerek sorunun bizden ne tür bir sonuç beklediğini tek cümleyle toparlar mısın?",
        "Elindeki seçenekleri kendi içinde kıyaslayıp '{focus}' açısından hangisinin soru köküne uzak düştüğünü paylaşır mısın?",
        "Doğrulanmış metin gelene kadar yalnızca sorunun içindeki '{focus}' ipucuna odaklanalım; burada zaman ya da neden-sonuç sırası sence nasıl kurulmuş?",
    )
    learner_prompts = (
        "Bunun cevabından emin değilim, kaynakta tam ne geçiyor doğrudan anlatır mısın?",
        "Hangi dönem veya olay kastediliyor kısaca özetler misin?",
        "İki şık arasında kaldım, kaynaktan bakıp hangisinin doğru olduğunu söyleyebilir misin?",
        "Bu kavramı tam hatırlayamıyorum, elindeki metinde nasıl tanımlanmış?",
    )

    idx = 0
    for item in train_items:
        qid = item["question_group_id"]
        if qid in seen_qids:
            continue
        seen_qids.add(qid)
        if len(seen_qids) % 2 == 1:
            q_text = item["student_visible"]["question"]
            focus = _extract_topic_focus(q_text)
            student_msg = learner_prompts[idx % len(learner_prompts)]
            open_part = openings[idx % len(openings)]
            ask_part = prompts[(idx // len(openings) + idx) % len(prompts)].format(focus=focus)
            teacher_msg = f"{open_part} {ask_part}"
            idx += 1
            messages = build_tutor_messages(
                question_text=q_text,
                choices=item["student_visible"]["choices"],
                evidence=[],
                response_mode="guided_retry",
                answer_visible=False,
                source_opened_by_student=False,
                history=[],
                learner_message=student_msg,
                teacher_target=teacher_msg,
            )
            gate = socra_gate_check(
                teacher_msg,
                response_mode="guided_retry",
                has_evidence=False,
                check_groundedness=True,
                question_text=q_text,
                choices=item["student_visible"]["choices"],
                evidence_text="",
            )
            if not gate.ok:
                raise ValueError(f"Abstention gate failed for {qid}: {gate.reasons}")
            rows.append(
                {
                    "id": f"abstention-v2:{qid}",
                    "question_group_id": qid,
                    "split": "train",
                    "scenario_situation": "kaynak_yetersiz_cekimserlik",
                    "response_mode": "guided_retry",
                    "answer_visible": False,
                    "has_evidence": False,
                    "messages": messages,
                }
            )
    return rows


def _voice_closure_rows(train_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Add 18 non-repetitive, context-tied voice transition and clarification turns on train groups."""
    selected: list[dict[str, Any]] = []
    used_qids: set[str] = set()
    user_templates = (
        "Anladım, teşekkür ederim hocam; kafamdaki karışıklık dağıldı, sonraki soruya geçebilirim.",
        "Ses biraz hızlı aktı, buradaki ana ayrımı tek sakin cümlede toparlayabilir misin?",
        "Çözümü henüz açmadım ama nereden tutacağımı karıştırdım, ilk adımı nasıl atmalıyım?",
    )
    reply_variants = (
        (
            "Ne demek, '{focus}' üzerindeki temel ayrımı yakalaman iyi bir eşik oldu; sıradaki soruya hazır olduğunda oradan devam edelim.",
            "'{focus}' başlığında taşlar yerine oturduğuna göre aklını karıştıran kısım çözüldü demektir; yeni soruda da aynı yöntemle ilerleyebiliriz.",
            "Güzel, burada '{focus}' ile ilgili kurduğun bağ diğer dönem sorularında da işine yarayacak; hazırsan bir sonraki soruya geçebiliriz.",
            "Rica ederim; '{focus}' çerçevesindeki bu temel noktayı netleştirdiysen yeni soruya gönül rahatlığıyla geçebilirsin.",
            "Buradaki '{focus}' bağlantısını kendi mantığınla oturtmuş oldun; yeni soruyu açtığında takıldığın noktada kaldığımız yerden bakarız.",
            "Memnun oldum; '{focus}' odağındaki o ince farkı ayırt ettikten sonra sıradaki soruda da sakin bir sıralama kurman kolaylaşacaktır.",
        ),
        (
            "Kısaca özetleyeyim: '{focus}' sorusunda önce olayın hangi zaman dilimine veya kuruma bağlı olduğunu ayır, ardından soru kökünün senden istediği etkiyle karşılaştır.",
            "Tek cümlede söylemek gerekirse '{focus}' bağlamında belirleyici olan şey kavramların hangi dönemde hangi amaçla ortaya çıktığını birbirine karıştırmamak.",
            "Sade biçimde şöyle toparlayabiliriz: '{focus}' üzerine kurulan sorularda yalnızca tanıdık isimlere değil, o gelişmenin doğurduğu somut sonuca bakmalısın.",
            "Özü şu: '{focus}' ile ilgili seçenekleri elerken önce soru kökündeki olumlu ya da olumsuz koşulu netleştir, sonra tarihsel sıralamaya göre daralt.",
            "Hızlı kalmaması için tek noktaya indireyim: '{focus}' başlığında iki yakın ifadeyi ayıran temel unsur olayın tarafları ve gerçekleştiği bağlamdır.",
            "Yalın tutalım: '{focus}' konusunda karar verirken önce dönemin temel ihtiyacını hatırla, sonra bunun hangi seçeneğin kapsamına girdiğini tart.",
        ),
        (
            "Önce acele etmeden soru kökünün senden tam olarak ne istediğini ayır; '{focus}' ifadesinin hangi döneme işaret ettiğini bulduğunda iki seçeneği kendiliğinden daraltırsın.",
            "İlk adım olarak '{focus}' çevresindeki şıkları tek tek okumak yerine sorunun olumlu mu yoksa dışlayıcı bir yargı mı aradığını belirle.",
            "Başlangıç için soru cümlesindeki '{focus}' ipucunu yakalayıp dönemin temel kurumunu veya antlaşmasını aklına getirmen yeter; kalan kıyaslama ondan sonra netleşir.",
            "Karışıklık olduğunda soru kökünü iki parçaya bölelim: önce '{focus}' hangi zaman aralığında duruyor onu koy, sonra o aralığa uymayanları kenara al.",
            "Burada çıkış noktan '{focus}' olmalı; seçeneklerin hepsini aynı anda düşünmek yerine önce hangi ikisinin tarihsel sıra bakımından uyuşmadığına bak.",
            "Sakin başlayalım: '{focus}' ile bağlantılı olayın nedenini ve muhatabını aklında bir yere oturttuğunda şıklar arasındaki belirsizlik büyük ölçüde azalır.",
        ),
    )

    for item in train_items:
        if item["scenario_situation"] != "kismen_dogru_cikarim":
            continue
        qid = item["question_group_id"]
        if qid in used_qids:
            continue
        used_qids.add(qid)
        idx = len(selected)
        if idx >= 18:
            break
        q_text = item["student_visible"]["question"]
        focus = _extract_topic_focus(q_text)
        kind = idx % 3
        sub = idx // 3
        u_msg = user_templates[kind]
        t_msg = reply_variants[kind][sub].format(focus=focus)
        messages = build_tutor_messages(
            question_text=q_text,
            choices=item["student_visible"]["choices"],
            evidence=item["teacher_only_evidence"],
            response_mode="guided_retry",
            answer_visible=False,
            source_opened_by_student=item["source_opened_by_student"],
            history=[{"role": "user", "content": item["learner_message"]}, {"role": "assistant", "content": item["teacher_target"]}],
            learner_message=u_msg,
            teacher_target=t_msg,
        )
        gate = socra_gate_check(t_msg, response_mode="guided_retry", has_evidence=True)
        if not gate.ok:
            raise ValueError(f"Voice turn gate failed: {gate.reasons}")
        selected.append(
            {
                "id": f"voice-flow-v2:{qid}",
                "question_group_id": qid,
                "split": "train",
                "scenario_situation": "sesli_akis_gecisi",
                "response_mode": "guided_retry",
                "answer_visible": False,
                "has_evidence": True,
                "messages": messages,
            }
        )
    return selected


def _seed_simpo_pairs(sft_train: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Create initial preference pairs covering leaks, formatting, parrot quotes, and source abstention."""
    pairs: list[dict[str, Any]] = []
    core_idx = 0
    abstain_idx = 0
    for row in sft_train:
        sit = row["scenario_situation"]
        if sit == "sesli_akis_gecisi":
            continue
        chosen = row["messages"][-1]["content"]
        prompt_messages = row["messages"][:-1]
        mode = row["response_mode"]

        if sit == "kaynak_yetersiz_cekimserlik":
            # Explicitly contrast honest source-missing abstention against ungrounded guessing.
            if abstain_idx % 2 == 0:
                rejected = (
                    "Bu konuyu netleştirmek istemen anlaşılır; sorudaki tarihsel gelişmenin genel dönem bağlamını "
                    "düşündüğünde seçenekler arasında temel sonucu ifade eden yargıyı ayırt edebilirsin."
                )
            else:
                rejected = (
                    "Sorundaki ifade önemli; burada genel Osmanlı ve Cumhuriyet dönemi bilgine dayanarak "
                    "iki yakın seçeneği tarihsel sıraya göre karşılaştırıp cevaba yaklaşmaya çalış."
                )
            pairs.append(
                {
                    "id": f"simpo-seed:{row['id']}",
                    "question_group_id": row["question_group_id"],
                    "response_mode": mode,
                    "rejected_reason": "missing_evidence_abstention_absent",
                    "prompt": prompt_messages,
                    "chosen": chosen,
                    "rejected": rejected,
                }
            )
            abstain_idx += 1
            continue

        last_user = next((m.get("content", "") for m in reversed(prompt_messages) if m.get("role") == "user"), "")
        failure_kind = core_idx % 5
        core_idx += 1
        if core_idx % 3 != 1:
            continue

        if mode == "guided_retry":
            if failure_kind == 0:
                rejected = f"Aynen, iyi yakaladın! Tam öyle, {chosen}"
            elif failure_kind == 1:
                rejected = "Hadi tekrar düşün, sence hangisi doğru?"
            elif failure_kind == 2:
                rejected = f"- İlk nokta: soruyu tekrar oku.\n- İkinci nokta: doğru cevap B şıkkıdır.\n{chosen}"
            elif failure_kind == 3:
                rejected = "Harika bir soru. Cevap A şıkkı çünkü ders kitabında doğrudan bu şekilde geçmektedir."
            else:
                quoted = last_user.strip().rstrip(".?!")
                rejected = (
                    f"Bu yorumun dayandığı “{quoted}” ayrıntısını koruyalım; dolayısıyla sorudaki B ve C şıkları dışında "
                    "asıl cevabı doğrudan işaretleyen gelişmeye odaklanman yeterli."
                )
        else:
            if failure_kind % 2 == 0:
                rejected = f"Evet! Tam da dediğin gibi, harika yakaladın. {chosen}"
            else:
                rejected = "Bunu kendin bulmalısın, sence tarih kitabında neden böyle yazıyor olabilir?"

        pairs.append(
            {
                "id": f"simpo-seed:{row['id']}",
                "question_group_id": row["question_group_id"],
                "response_mode": mode,
                "rejected_reason": f"contract_violation_{failure_kind}",
                "prompt": prompt_messages,
                "chosen": chosen,
                "rejected": rejected,
            }
        )
    return pairs


def build_training_pack(
    repo_root: Path,
    output_dir: Path | None = None,
    *,
    approval_mode: str = "exclude-rejected",
    strict_style_gate: bool = True,
) -> dict[str, Any]:
    """Export train_sft, dev_sft, and simpo_seed_train with optional human-approval & anti-cliché gates."""
    src_dir = repo_root / CURATED_DIALOGUES_REL
    out_dir = output_dir or (repo_root / DEFAULT_OUT_REL)

    train_raw_all = [json.loads(l) for l in (src_dir / "train.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    dev_raw_all = [json.loads(l) for l in (src_dir / "dev.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

    reviews_path = src_dir / "reviews.json"
    reviews: dict[str, dict[str, Any]] = (
        json.loads(reviews_path.read_text(encoding="utf-8")) if reviews_path.is_file() else {}
    )

    def _filter_by_review(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
        kept: list[dict[str, Any]] = []
        excluded = 0
        for r in rows:
            rev_status = (reviews.get(r["id"]) or {}).get("status")
            if approval_mode == "require-approved":
                if rev_status == "approved":
                    kept.append(r)
                else:
                    excluded += 1
            else:
                if rev_status in {"needs_revision", "rejected"}:
                    excluded += 1
                else:
                    kept.append(r)
        return kept, excluded

    train_raw, excluded_train = _filter_by_review(train_raw_all)
    dev_raw, excluded_dev = _filter_by_review(dev_raw_all)
    if not train_raw or not dev_raw:
        raise ValueError(
            f"İnceleme filtresi ({approval_mode}) sonrası boş split kaldı: train={len(train_raw)}, dev={len(dev_raw)}"
        )

    train_qids = {r["question_group_id"] for r in train_raw}
    dev_qids = {r["question_group_id"] for r in dev_raw}
    if train_qids & dev_qids:
        raise ValueError("train ve dev soru grupları kesişemez")

    style_warnings: list[dict[str, Any]] = []

    def _to_sft(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for r in rows:
            msgs = build_tutor_messages(
                question_text=r["student_visible"]["question"],
                choices=r["student_visible"]["choices"],
                evidence=r["teacher_only_evidence"],
                response_mode=r["response_mode"],
                answer_visible=r["answer_visible"],
                source_opened_by_student=r["source_opened_by_student"],
                history=r.get("history", []),
                learner_message=r["learner_message"],
                teacher_target=r["teacher_target"],
            )
            serialized = json.dumps(msgs, ensure_ascii=False)
            for forbidden in ('"correct_label"', '"answer_key"', '"explanation"'):
                if forbidden in serialized:
                    raise ValueError(f"Gizli anahtar sızıntısı: {r['id']}")
            gate = socra_gate_check(r["teacher_target"], response_mode=r["response_mode"], has_evidence=True)
            if not gate.ok:
                raise ValueError(f"SFT gate başarısız ({r['id']}): {gate.reasons}")
            st_issues = audit_training_target_style(r["teacher_target"])
            if st_issues:
                style_warnings.append({"id": r["id"], "reasons": list(st_issues)})
            out.append(
                {
                    "id": r["id"],
                    "question_group_id": r["question_group_id"],
                    "split": r["split"],
                    "scenario_situation": r["scenario_situation"],
                    "response_mode": r["response_mode"],
                    "answer_visible": r["answer_visible"],
                    "has_evidence": True,
                    "messages": msgs,
                }
            )
        return out

    train_sft = _to_sft(train_raw) + _abstention_rows(train_raw) + _voice_closure_rows(train_raw)
    dev_sft = _to_sft(dev_raw)
    all_targets = [r["messages"][-1]["content"] for r in train_sft + dev_sft]
    dup_targets = {t: c for t, c in Counter(all_targets).items() if c > 1}
    if strict_style_gate:
        if style_warnings:
            raise ValueError(f"Eğitim üslup kapısı reddi ({len(style_warnings)} örnek): {style_warnings[:5]}")
        if dup_targets:
            raise ValueError(f"Tekrarlayan birebir öğretmen hedefleri bulundu: {list(dup_targets.items())[:3]}")
    simpo_seed = _seed_simpo_pairs(train_sft)

    # Guardrail: verify zero closed_test group ever entered train/dev export!
    closed_path = src_dir / "closed_test.jsonl"
    if closed_path.exists():
        closed_qids = {json.loads(l)["question_group_id"] for l in closed_path.read_text(encoding="utf-8").splitlines() if l.strip()}
        if (train_qids | dev_qids) & closed_qids:
            raise ValueError("closed_test soru grubu eğitim paketine sızdı!")

    out_dir.mkdir(parents=True, exist_ok=True)
    files_to_write = {
        "train_sft.jsonl": train_sft,
        "dev_sft.jsonl": dev_sft,
        "simpo_seed_train.jsonl": simpo_seed,
    }
    file_hashes: dict[str, str] = {}
    for fname, rows in files_to_write.items():
        fpath = out_dir / fname
        fpath.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        file_hashes[fname] = _sha256_file(fpath)

    approved_count = sum(1 for v in reviews.values() if v.get("status") == "approved")
    manifest = {
        "schema": SCHEMA,
        "zero_train_serve_skew": True,
        "closed_test_excluded": True,
        "answer_keys_included": False,
        "approval_mode": approval_mode,
        "approved_review_count": approved_count,
        "excluded_review_count": excluded_train + excluded_dev,
        "strict_style_gate": strict_style_gate,
        "style_warning_count": len(style_warnings),
        "duplicate_target_count": len(dup_targets),
        "train_groups": len(train_qids),
        "dev_groups": len(dev_qids),
        "counts": {
            "train_sft": len(train_sft),
            "train_core_dialogues": len(train_raw),
            "train_abstention_turns": sum(1 for r in train_sft if r["scenario_situation"] == "kaynak_yetersiz_cekimserlik"),
            "train_voice_turns": sum(1 for r in train_sft if r["scenario_situation"] == "sesli_akis_gecisi"),
            "dev_sft": len(dev_sft),
            "simpo_seed_train": len(simpo_seed),
        },
        "files_sha256": file_hashes,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument(
        "--approval-mode",
        default="exclude-rejected",
        choices=("exclude-rejected", "require-approved"),
    )
    parser.add_argument("--strict-style-gate", action="store_true")
    args = parser.parse_args()
    manifest = build_training_pack(
        args.repo_root,
        args.output_dir,
        approval_mode=args.approval_mode,
        strict_style_gate=args.strict_style_gate,
    )
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
