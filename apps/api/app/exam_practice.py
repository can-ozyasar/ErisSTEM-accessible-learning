"""Procedural practice with sourced annual arrangements, not official exam questions."""
from __future__ import annotations

import hashlib
import json
import os
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse
from uuid import uuid4

import pymupdf
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator

from .learning_operations import LearningOperationsStore, StrictInput
from .local_tts import prewarm_history_speech_async
from .question_scope import visual_dependency_reasons
from .tutor_coach import CoachContext, warmup_prefix_cache
from .tutor_coach import coach as build_coach_reply

VERIFIED_AT = "2026-10-09"
LGS_SOURCE = "https://odsgm.meb.gov.tr/meb_iys_dosyalar/2026_04/69cfb9daaf8f2557696260_LGS_Basvuru_ve_Uygulama_K%C4%B1lavuzu_2026.pdf"
YKS_SOURCE = "https://dokuman.osym.gov.tr/pdfdokuman/2026/YKS/basvuru_kilavuz06022026.pdf"
EKPSS_SOURCE = "https://dokuman.osym.gov.tr/pdfdokuman/2026/EKPSS/kilavuz_ekpd0402026.pdf"

_MEB_SOURCE_TITLES = {
    "tarih-9sinif-ders-kitabi_20261006.pdf": "MEB 9. Sınıf Tarih Ders Kitabı",
    "tarih-10sinif-ders-kitabi_20261013.pdf": "MEB 10. Sınıf Tarih Ders Kitabı",
    "tarih-11sinif-ders-kitabi_20260908.pdf": "MEB 11. Sınıf Tarih Ders Kitabı",
    "inkilap-12-aday-eba.pdf": "MEB 12. Sınıf T.C. İnkılap Tarihi ve Atatürkçülük",
    "ayt-konu-ozetleri.pdf": "OGM Materyal AYT Tarih Konu Özetleri",
}


@lru_cache(maxsize=1)
def _curated_evidence_map() -> dict[str, list]:
    """Cleaned and MEB-supplemented evidence excerpts for Deneme Kitabi 1-5 (SHA-256 & PDF bbox verified)."""
    here = Path(__file__).resolve()
    candidates = [Path("/private/ayt-history-exam/curated-evidence-deneme-1-5.json")]
    if len(here.parents) > 3:
        candidates.append(here.parents[3] / "data/private/ayt-history-exam/curated-evidence-deneme-1-5.json")
    candidates.append(here.parent / "data/evidence_curated_deneme_1_5.json")
    for path in candidates:
        try:
            if path.is_file():
                data = json.loads(path.read_text(encoding="utf-8"))
                mapping = data.get("evidence_by_question") or {}
                return {str(k): list(v) for k, v in mapping.items() if isinstance(v, list)}
        except (OSError, ValueError):
            continue
    return {}


@lru_cache(maxsize=1)
def _evidence_quarantine() -> frozenset[str]:
    """Questions whose attached MEB passage was judged unrelated (scripts/judge_evidence_relevance.py --all)."""
    try:
        data = json.loads((Path(__file__).parent / "data" / "evidence_quarantine.json").read_text(encoding="utf-8"))
        return frozenset(str(item) for item in data.get("question_ids", []))
    except (OSError, ValueError):
        return frozenset()


def _usable_evidence(task: dict) -> list:
    """Return curated MEB evidence first; abstain when an item's evidence was quarantined as off-topic."""
    qid = str(task.get("id") or "")
    curated = _curated_evidence_map().get(qid)
    if curated is not None:
        return curated
    if qid in _evidence_quarantine():
        return []
    return list(task.get("evidence") or [])



class ExamSlot(BaseModel):
    id: str
    title: str
    base_minutes: int
    extra_minutes: int


class ExamProfile(BaseModel):
    id: str
    title: str
    year: int = 2026
    verified_at: str = VERIFIED_AT
    source_url: str
    source_section: str
    arrangement: str
    slots: list[ExamSlot]


PROFILES = (
    ExamProfile(id="lgs-reader-2026", title="2026 LGS — total görme yetersizliği düzenlemesi",
                source_url=LGS_SOURCE, source_section="Genel açıklamalar ve 8.1.2",
                arrangement="Okuyucu ve kodlayıcı, tek kişilik salon, 20 dakika ek süre; görsel sorular yerine eş değer sorular.",
                slots=[ExamSlot(id="verbal", title="Sözel oturum", base_minutes=75, extra_minutes=20),
                       ExamSlot(id="numeric", title="Sayısal oturum", base_minutes=80, extra_minutes=20)]),
    ExamProfile(id="yks-reader-2026", title="2026 YKS — okuyucu yardımı alan görme engelli aday",
                source_url=YKS_SOURCE, source_section="Sınav süreleri; 7.11.2 ve 7.11.3",
                arrangement="Bu profil okuyucu yardımı alan görme engelli adaylara ait süreleri gösterir. Diğer yardım/sağlık düzenlemelerine otomatik uygulanmaz.",
                slots=[ExamSlot(id="tyt", title="TYT", base_minutes=165, extra_minutes=30),
                       ExamSlot(id="ayt", title="AYT", base_minutes=180, extra_minutes=50),
                       ExamSlot(id="ydt", title="YDT", base_minutes=120, extra_minutes=60)]),
    ExamProfile(id="ekpss-reader-2026", title="2026 EKPSS — kitapçığı okuyamayan, okuyucu yardımı alan aday",
                source_url=EKPSS_SOURCE, source_section="1.2, 1.4 ve 3.1 sınav süresi tablosu",
                arrangement="Görme engelli grubu: okuyucu veya okuyucu-işaretleyici yardımıyla kitapçığı hiç okuyamayan aday için 40 dakika ek süre.",
                slots=[ExamSlot(id="single", title="Tek oturum", base_minutes=60, extra_minutes=40)]),
    ExamProfile(id="ekpss-self-read-2026", title="2026 EKPSS — soruları kendisi okuyabilen aday",
                source_url=EKPSS_SOURCE, source_section="3.1 sınav süresi tablosu, görme engelli grubu 2b",
                arrangement="Bu alt grupta yalnız işaretleyici yardımı alanlar dahil ek süre yoktur. Az görmeye ilişkin diğer koşullar ayrı alt gruptur.",
                slots=[ExamSlot(id="single", title="Tek oturum", base_minutes=60, extra_minutes=0)]),
)

# Intentionally short, wholly authored material for navigation/reader practice.
TASKS = (
    {"id": "e1", "question": "Bir düzlemde merkeze 4 birim uzaklıktaki bütün noktalar hangi şekli oluşturur?",
     "choices": ["Çember", "Doğru parçası", "Üçgen"], "correct": 0,
     "explanation": "Merkeze eşit uzaklıktaki bütün noktalar çemberi oluşturur."},
    {"id": "e2", "question": "Bir listede elma ve su, diğerinde su ve ekmek var. İki listede de bulunan hangisidir?",
     "choices": ["Elma", "Su", "Ekmek"], "correct": 1,
     "explanation": "Su her iki listede bulunur; ortak elemandır."},
    {"id": "e3", "question": "Yapılacaklar: okuma ve yazma. Tamamlanan: okuma. Henüz tamamlanmamış iş hangisidir?",
     "choices": ["Yazma", "Okuma", "İkisi de tamamlandı"], "correct": 0,
     "explanation": "Yazma yapılacaklar listesinde bulunur, tamamlananlar listesinde bulunmaz."},
    {"id": "e4", "question": "Yarıçapı sıfırdan büyük bir çemberin merkezi çemberin üzerinde midir?",
     "choices": ["Evet", "Yalnız büyükse", "Hayır"], "correct": 2,
     "explanation": "Merkezin kendisine uzaklığı sıfırdır; bu, pozitif yarıçapa eşit değildir."},
    {"id": "e5", "question": "Bir kümede aynı elemanı iki kez yazmak yeni bir eleman ekler mi?",
     "choices": ["Her zaman", "Hayır", "Yalnız eleman sayıysa"], "correct": 1,
     "explanation": "Kümede bir eleman tekrar yazıldığında yeni bir eleman oluşmaz."},
    {"id": "e6", "question": "Kapalı ve köşesiz bir şeklin merkeze uzaklıkları farklı. Bu bilgiler çember olduğunu gösterir mi?",
     "choices": ["Evet, köşesiz olması yeter", "Evet, kapalı olması yeter", "Hayır"], "correct": 2,
     "explanation": "Çember için merkeze eşit uzaklık koşulu da gerekir."},
)
BANK_CHECKSUM = hashlib.sha256(json.dumps(TASKS, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


class EvidenceReference(BaseModel):
    """A short, reviewable MEB evidence reference; never a whole source PDF."""

    model_config = ConfigDict(extra="forbid")
    source_checksum: str = Field(pattern=r"^[0-9a-f]{64}$")
    page: int = Field(ge=1)
    bbox: tuple[float, float, float, float]
    source_id: str = Field(min_length=8, max_length=80)
    source_kind: Literal["meb_textbook"]
    # PDF atomları bazen birden çok cümle içerir. Runtime record keeps the
    # auditable excerpt; the coach separately bounds what enters an LLM/TTS
    # prompt via ``_short_evidence``.
    quote: str = Field(min_length=8, max_length=2000)
    role: Literal["primary", "context", "relation", "contrast"] = "primary"


class VerifiedMebSource(BaseModel):
    """An official MEB textbook source permitted in a student exam package."""

    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=8, max_length=80)
    kind: Literal["meb_textbook"]
    title: str = Field(min_length=8, max_length=240)
    canonical_url: str = Field(min_length=16, max_length=1000)
    source_checksum: str = Field(pattern=r"^[0-9a-f]{64}$")
    relative_path: str = Field(min_length=5, max_length=240)
    page_count: int = Field(ge=1, le=600)

    @model_validator(mode="after")
    def official_meb_host(self):
        host = (urlparse(self.canonical_url).hostname or "").lower()
        if not host.endswith((".meb.gov.tr", ".eba.gov.tr")):
            raise ValueError("Kaynak bağlantısı resmî MEB alan adında olmalı")
        path = Path(self.relative_path)
        if path.is_absolute() or ".." in path.parts or path.suffix.lower() != ".pdf":
            raise ValueError("Kaynak yolu MEB klasöründeki göreli PDF adı olmalı")
        return self


class AytHistoryQuestion(BaseModel):
    """A reviewed original or locally licensed question accepted by the runtime."""

    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{3,79}$")
    authorship: Literal["original", "licensed_local_pilot", "ai_source_reviewed_local_pilot", "sourced_deneme_local_pilot"]
    # An AI review is useful triage, but it is not sufficient evidence for a
    # student-facing answer key.  Keeping this as a literal makes it
    # impossible to accidentally publish an AI-only candidate pack.
    review_method: Literal["human_pdf_crop_review", "license_bound_pdf_crop_review", "ai_source_consensus_pdf_review", "source_pdf_answer_key_verified"]
    review_artifact_checksum: str = Field(pattern=r"^[0-9a-f]{64}$")
    topic: str = Field(min_length=2, max_length=160)
    outcome: str = Field(min_length=2, max_length=240)
    split: Literal["development", "retrieval_test", "system_acceptance", "pilot"]
    question: str = Field(min_length=12, max_length=3000)
    spoken_question: str = Field(min_length=12, max_length=3000)
    choices: list[str] = Field(min_length=5, max_length=5)
    correct_label: Literal["A", "B", "C", "D", "E"]
    explanation: str = Field(min_length=12, max_length=1200)
    evidence: list[EvidenceReference] = Field(default_factory=list, max_length=3)
    # AI consensus on a larger set does not establish coverage of the final
    # truncated bundle. An independent, bundle-specific gate is required.
    final_bundle_verified: bool = False
    visual_dependency: Literal[False] = False
    visual_description_reviewed: Literal[False] = False
    status: Literal["approved"] = "approved"
    source_pdf_name: str | None = Field(default=None, max_length=160)
    source_pdf_checksum: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    source_page: int | None = Field(default=None, ge=1)
    source_question_number: int | None = Field(default=None, ge=1)
    exam_year: int | None = Field(default=None, ge=2018, le=2026)

    @model_validator(mode="after")
    def safe_for_audio_exam(self):
        if self.authorship == "original":
            if self.review_method != "human_pdf_crop_review":
                raise ValueError("özgün soru insan PDF kırpımı incelemesiyle onaylanmalı")
            if not self.evidence:
                raise ValueError("özgün soru için en az bir MEB kanıtı gerekli")
        if self.authorship == "licensed_local_pilot":
            if self.review_method != "license_bound_pdf_crop_review":
                raise ValueError("izinli yerel soru lisans-kayıt bağlı PDF incelemesiyle onaylanmalı")
            if not self.evidence:
                raise ValueError("izinli yerel soru için en az bir MEB kanıtı gerekli")
        if self.authorship == "ai_source_reviewed_local_pilot":
            if self.review_method != "ai_source_consensus_pdf_review":
                raise ValueError("AI kaynak-doğrulamalı soru AI kaynak uzlaşması incelemesi taşımalı")
            if not self.evidence:
                raise ValueError("AI kaynak-doğrulamalı soru için en az bir MEB kanıtı gerekli")
        if self.authorship == "sourced_deneme_local_pilot":
            if self.review_method != "source_pdf_answer_key_verified":
                raise ValueError("deneme/tarama sorusu kaynak PDF cevap anahtarı doğrulaması taşımalı")
            if not self.evidence and self.final_bundle_verified:
                raise ValueError("kanıtsız deneme sorusu doğrulanmış kanıt demeti bildiremez")
        if len({item.strip() for item in self.choices}) != 5 or any(not item.strip() for item in self.choices):
            raise ValueError("Beş benzersiz ve boş olmayan şık gerekli")
        if self.question.lstrip().casefold().startswith("kaynağa göre"):
            raise ValueError("Öğrenciye gösterilen deneme sorusu kaynak metne bağımlı 'Kaynağa göre' köküyle başlayamaz")
        if self.spoken_question.lstrip().casefold().startswith("kaynağa göre"):
            raise ValueError("Öğrenciye dinletilen deneme sorusu kaynak metne bağımlı 'Kaynağa göre' köküyle başlayamaz")
        visual_reasons = visual_dependency_reasons({"stem": self.question, "choices": self.choices})
        if visual_reasons:
            raise ValueError("Görsel veya tabloya bağımlı soru ilk AYT Tarih paketi kapsamı dışında")
        return self


class AytHistoryExamPack(BaseModel):
    """The only non-synthetic AYT package the local student runtime accepts."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)
    schema_name: Literal["ayt-history-exam-pack-v1"] = Field(alias="schema")
    pack_id: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{3,79}$")
    content_mode: Literal["original_120", "licensed_local_pilot", "ai_source_reviewed_local_pilot", "sourced_deneme_local_pilot"] = "original_120"
    licensed_question_source_checksum: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    license_record_checksum: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    question_source_name: str | None = Field(default=None, max_length=160)
    answer_key_checksum: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")
    category_id: str | None = Field(default=None, max_length=80)
    pack_title: str | None = Field(default=None, max_length=160)
    pack_subtitle: str | None = Field(default=None, max_length=240)
    student_publication_allowed: Literal[False] = False
    sources: list[VerifiedMebSource] = Field(default_factory=list, max_length=20)
    questions: list[AytHistoryQuestion] = Field(min_length=1, max_length=200)

    @model_validator(mode="after")
    def exactly_one_frozen_split_per_question(self):
        if len({item.id for item in self.questions}) != len(self.questions):
            raise ValueError("Deneme paketinde benzersiz soru kimlikleri gerekli")
        if self.content_mode == "original_120":
            if not self.sources or len(self.questions) != 120 or any(item.authorship != "original" for item in self.questions):
                raise ValueError("özgün paket 120 özgün soru içermeli")
            expected = {"development": 72, "retrieval_test": 24, "system_acceptance": 24}
            actual = {name: sum(item.split == name for item in self.questions) for name in expected}
            if actual != expected:
                raise ValueError("Paket bölümleri 72 geliştirme, 24 retrieval testi ve 24 sistem kabulü olmalı")
        elif self.content_mode == "licensed_local_pilot":
            if (not self.sources or not self.licensed_question_source_checksum or not self.license_record_checksum
                    or any(item.authorship != "licensed_local_pilot" or item.split != "pilot" for item in self.questions)):
                raise ValueError("izinli yerel pilot için lisans zinciri ve yalnız pilot soruları gerekli")
        elif self.content_mode == "ai_source_reviewed_local_pilot":
            allowed = {"licensed_local_pilot", "ai_source_reviewed_local_pilot"}
            if (not self.sources or not self.licensed_question_source_checksum or not self.license_record_checksum
                    or any(item.authorship not in allowed or item.split != "pilot" for item in self.questions)
                    or not any(item.authorship == "ai_source_reviewed_local_pilot" for item in self.questions)):
                raise ValueError("AI kaynak-doğrulamalı pilot için lisans zinciri, yalnız pilot soruları ve en az bir AI denetimli soru gerekli")
        else:
            allowed = {"licensed_local_pilot", "ai_source_reviewed_local_pilot", "sourced_deneme_local_pilot"}
            if (not self.licensed_question_source_checksum or not self.answer_key_checksum
                    or any(item.authorship not in allowed or item.split != "pilot" for item in self.questions)):
                raise ValueError("Kaynaklı deneme paketi için kaynak PDF, cevap anahtarı checksum'ı ve pilot soruları gerekli")
        sources = {item.id: item for item in self.sources}
        if len(sources) != len(self.sources):
            raise ValueError("Kaynak kataloğunda benzersiz kaynak kimlikleri gerekli")
        for question in self.questions:
            for evidence in question.evidence:
                source = sources.get(evidence.source_id)
                if source is None or source.kind != evidence.source_kind or source.source_checksum != evidence.source_checksum:
                    raise ValueError("Her kanıt paketin doğrulanmış MEB kaynak kataloğuyla eşleşmeli")
        return self


class DenemeCategory(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{1,79}$")
    title: str = Field(min_length=2, max_length=120)
    description: str = Field(min_length=2, max_length=240)


class DenemeCatalogEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pack_id: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{3,79}$")
    category_id: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{1,79}$")
    title: str = Field(min_length=2, max_length=160)
    subtitle: str = Field(min_length=2, max_length=240)
    relative_path: str = Field(min_length=5, max_length=240)
    question_count: int = Field(ge=1, le=200)
    verified_evidence_count: int = Field(ge=0, le=200)
    pack_checksum: str = Field(pattern=r"^[0-9a-f]{64}$")

    @model_validator(mode="after")
    def safe_relative_path(self):
        path = Path(self.relative_path)
        if path.is_absolute() or ".." in path.parts or path.suffix.lower() != ".json":
            raise ValueError("Deneme paketi yolu katalog klasörü içinde göreli JSON dosyası olmalı")
        return self


class DenemeCatalog(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)
    schema_name: Literal["ayt-history-deneme-catalog-v1"] = Field(alias="schema")
    default_pack_id: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{3,79}$")
    categories: list[DenemeCategory] = Field(min_length=1, max_length=20)
    packs: list[DenemeCatalogEntry] = Field(min_length=1, max_length=300)

    @model_validator(mode="after")
    def valid_catalog(self):
        category_ids = {item.id for item in self.categories}
        if len(category_ids) != len(self.categories):
            raise ValueError("Katalog kategorileri benzersiz olmalı")
        pack_ids = {item.pack_id for item in self.packs}
        if len(pack_ids) != len(self.packs):
            raise ValueError("Katalog paket kimlikleri benzersiz olmalı")
        if self.default_pack_id not in pack_ids:
            raise ValueError("Varsayılan deneme paketi katalogda yer almalı")
        if any(item.category_id not in category_ids for item in self.packs):
            raise ValueError("Her paket tanımlı bir kategoriye bağlı olmalı")
        return self


def _task_checksum(tasks: tuple[dict, ...]) -> str:
    return hashlib.sha256(json.dumps(tasks, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def verify_pack_sources(pack: AytHistoryExamPack, source_root: Path) -> None:
    """Bind the authored pack to mounted PDF bytes and page geometry."""
    root = source_root.resolve()
    for source in pack.sources:
        path = (root / source.relative_path).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError("Paket kaynağı MEB klasöründe bulunamadı")
        with path.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != source.source_checksum:
                raise ValueError("Paket kaynağı PDF checksum'ı uyuşmuyor")
        with pymupdf.open(path) as pdf:
            if len(pdf) != source.page_count:
                raise ValueError("Paket kaynağı PDF sayfa sayısı uyuşmuyor")
            for question in pack.questions:
                for evidence in question.evidence:
                    if evidence.source_id != source.id:
                        continue
                    if evidence.page > len(pdf):
                        raise ValueError("Kanıt sayfası kaynak PDF dışında")
                    page = pdf[evidence.page - 1]
                    rect = pymupdf.Rect(evidence.bbox)
                    if rect.is_empty or not page.rect.contains(rect):
                        raise ValueError("Kanıt konumu kaynak PDF sayfası dışında")


def _validate_and_extract_pack(pack_path: str, source_root: Path, expected_checksum: str | None = None) -> tuple[AytHistoryExamPack, tuple[dict, ...]]:
    path = Path(pack_path)
    raw = path.read_bytes()
    if expected_checksum is not None and hashlib.sha256(raw).hexdigest() != expected_checksum:
        raise ValueError("Deneme paketi checksum değeri uyuşmuyor")
    payload = json.loads(raw.decode("utf-8"))
    pack = AytHistoryExamPack.model_validate(payload)
    verify_pack_sources(pack, source_root)
    tasks = tuple({"id": item.id, "question": item.question, "spoken_question": item.spoken_question,
                   "choices": item.choices, "correct": "ABCDE".index(item.correct_label),
                   "explanation": item.explanation, "topic": item.topic,
                   "evidence": ([evidence.model_dump() for evidence in item.evidence]
                                if item.authorship != "ai_source_reviewed_local_pilot" or item.final_bundle_verified
                                else [])}
                  for item in pack.questions)
    return pack, tasks


@lru_cache(maxsize=64)
def _cached_catalog_pack(catalog_path: str, pack_id: str, source_root: str) -> tuple[str, str | None, str, tuple[dict, ...]]:
    catalog_file = Path(catalog_path).resolve()
    catalog = DenemeCatalog.model_validate_json(catalog_file.read_bytes())
    entry = next((item for item in catalog.packs if item.pack_id == pack_id), None)
    if entry is None:
        raise KeyError(pack_id)
    pack_file = (catalog_file.parent / entry.relative_path).resolve()
    if not pack_file.is_relative_to(catalog_file.parent) or not pack_file.is_file():
        raise ValueError("Katalog paketi dosya yolu geçersiz")
    pack, tasks = _validate_and_extract_pack(str(pack_file), Path(source_root), entry.pack_checksum)
    if pack.pack_id != entry.pack_id or len(tasks) != entry.question_count:
        raise ValueError("Katalog girişi paket içeriğiyle uyuşmuyor")
    return entry.pack_id, pack.content_mode, entry.title, tasks


def _load_catalog(catalog_path: str = "") -> tuple[DenemeCatalog, Path] | None:
    configured = catalog_path or os.getenv("AYT_HISTORY_EXAM_CATALOG", "").strip()
    if not configured:
        return None
    try:
        catalog_file = Path(configured).resolve()
        catalog = DenemeCatalog.model_validate_json(catalog_file.read_bytes())
        return catalog, catalog_file
    except (OSError, ValueError) as error:
        raise HTTPException(503, "AYT Tarih deneme kataloğu geçerli veya hazır değil") from error


def resolve_pack_tasks(pack_id: str | None = None) -> tuple[str | None, str | None, str | None, tuple[dict, ...]]:
    """Resolve tasks for either a catalog pack_id or the legacy single-pack/synthetic runtime."""
    loaded = _load_catalog()
    if loaded is not None:
        catalog, catalog_file = loaded
        target_id = pack_id or catalog.default_pack_id
        source_root = os.getenv("AYT_HISTORY_SOURCE_ROOT", "data/meb")
        try:
            resolved_id, mode, title, tasks = _cached_catalog_pack(str(catalog_file), target_id, source_root)
            return resolved_id, mode, title, tasks
        except KeyError as error:
            raise HTTPException(404, "Deneme paketi bulunamadı") from error
        except (OSError, json.JSONDecodeError, ValueError) as error:
            raise HTTPException(503, "AYT Tarih deneme paketi geçerli veya hazır değil") from error

    tasks = active_tasks()
    mode = active_pack_mode()
    if pack_id is not None:
        configured = os.getenv("AYT_HISTORY_EXAM_PACK", "").strip()
        active_id = None
        if configured:
            try:
                active_id = AytHistoryExamPack.model_validate_json(Path(configured).read_bytes()).pack_id
            except (OSError, ValueError):
                active_id = None
        if pack_id != active_id:
            raise HTTPException(404, "Deneme paketi bulunamadı")
    return None, mode, None, tasks


@lru_cache(maxsize=2)
def active_tasks(pack_path: str = "") -> tuple[dict, ...]:
    """Use the synthetic rehearsal only until a complete reviewed pack is mounted.

    A configured production pack is fail-closed: malformed, partial or
    unreviewed content must never silently fall back to a mixed question set.
    """
    configured = pack_path or os.getenv("AYT_HISTORY_EXAM_PACK", "").strip()
    if not configured:
        return TASKS
    try:
        _, tasks = _validate_and_extract_pack(configured, Path(os.getenv("AYT_HISTORY_SOURCE_ROOT", "data/meb")))
    except (OSError, json.JSONDecodeError, ValueError) as error:
        raise HTTPException(503, "AYT Tarih deneme paketi geçerli veya hazır değil") from error
    return tasks


@lru_cache(maxsize=2)
def active_pack_mode(pack_path: str = "") -> str | None:
    """Return only the declared delivery mode, never question or answer data."""
    configured = pack_path or os.getenv("AYT_HISTORY_EXAM_PACK", "").strip()
    if not configured:
        return None
    try:
        payload = json.loads(Path(configured).read_text(encoding="utf-8"))
        return AytHistoryExamPack.model_validate(payload).content_mode
    except (OSError, json.JSONDecodeError, ValueError) as error:
        raise HTTPException(503, "AYT Tarih deneme paketi geçerli veya hazır değil") from error


def legacy_ai_task_checksum(tasks: tuple[dict, ...]) -> str | None:
    """Recognize finished sessions from before AI bundle gating, without reopening their evidence."""
    configured = os.getenv("AYT_HISTORY_EXAM_PACK", "").strip()
    if not configured:
        return None
    try:
        pack = AytHistoryExamPack.model_validate_json(Path(configured).read_bytes())
        if pack.content_mode != "ai_source_reviewed_local_pilot":
            return None
        verify_pack_sources(pack, Path(os.getenv("AYT_HISTORY_SOURCE_ROOT", "data/meb")))
        legacy_evidence = {item.id: [ref.model_dump() for ref in item.evidence]
                           for item in pack.questions if item.authorship == "ai_source_reviewed_local_pilot"
                           and not item.final_bundle_verified}
        legacy = tuple({**task, "evidence": legacy_evidence[task["id"]]} if task["id"] in legacy_evidence else task
                       for task in tasks)
        return _task_checksum(legacy) if legacy_evidence else None
    except (OSError, ValueError):
        return None


class ExamCreate(StrictInput):
    profile_id: str
    slot_id: str
    arrangement_confirmed: Literal[True]
    mode: Literal["short", "full"] = "short"
    short_minutes: int = Field(default=5, ge=1, le=60)
    pack_id: str | None = None


class ExamAnswer(StrictInput):
    revision: int = Field(ge=1)
    question_id: str
    answer: str | None
    flagged: bool = False


class ExamCoachTurn(StrictInput):
    revision: int = Field(ge=1)
    turn: int = Field(ge=1, le=8)
    learner_response: str = Field(default="", max_length=1000)
    external_coach_consent: bool = False


class ExamReviewRetry(StrictInput):
    revision: int = Field(ge=1)
    choice_id: str
    reason: str = Field(default="", max_length=1000)


class ExamStore:
    def __init__(self, records: LearningOperationsStore):
        self.records = records

    def now(self):
        return datetime.now(UTC).timestamp()

    def tasks(self) -> tuple[dict, ...]:
        return active_tasks()

    def bank_checksum(self) -> str:
        return _task_checksum(self.tasks())

    def _tasks_for_pack(self, pack_id: str | None) -> tuple[dict, ...]:
        if pack_id is None:
            return self.tasks()
        _, _, _, tasks = resolve_pack_tasks(pack_id)
        return tasks

    def pack_file_path(self, pack_id: str | None) -> Path | None:
        """Return the active pack file path for checksum-bound V5 audio resolution."""
        if pack_id is not None:
            loaded = _load_catalog()
            if loaded is not None:
                catalog, catalog_file = loaded
                entry = next((item for item in catalog.packs if item.pack_id == pack_id), None)
                if entry is not None:
                    pack_file = (catalog_file.parent / entry.relative_path).resolve()
                    if pack_file.is_relative_to(catalog_file.parent) and pack_file.is_file():
                        return pack_file
        configured = os.getenv("AYT_HISTORY_EXAM_PACK", "").strip()
        return Path(configured) if configured else None

    def _pack_checksum(self, pack_id: str | None) -> str:
        if pack_id is None:
            return self.bank_checksum()
        return _task_checksum(self._tasks_for_pack(pack_id))

    def availability(self) -> dict:
        """Expose package size and mode for the exam start screen, never answer data."""
        loaded = _load_catalog()
        if loaded is not None:
            catalog, _ = loaded
            resolved_id, mode, title, tasks = resolve_pack_tasks(catalog.default_pack_id)
            question_count = len(tasks)
            return {
                "title": title or "AYT Tarih Denemeleri",
                "content_mode": mode,
                "question_count": question_count,
                "session_question_count": question_count,
                "catalog_enabled": True,
                "default_pack_id": resolved_id,
                "total_pack_count": len(catalog.packs),
                "total_question_count": sum(item.question_count for item in catalog.packs),
                "categories": [item.model_dump() for item in catalog.categories],
                "packs": [
                    {
                        "pack_id": item.pack_id,
                        "category_id": item.category_id,
                        "title": item.title,
                        "subtitle": item.subtitle,
                        "question_count": item.question_count,
                        "verified_evidence_count": item.verified_evidence_count,
                    }
                    for item in catalog.packs
                ],
            }

        mode = active_pack_mode()
        titles = {
            "original_120": "Özgün AYT Tarih denemesi",
            "licensed_local_pilot": "AYT Tarih yerel pilot paketi",
            "ai_source_reviewed_local_pilot": "AYT Tarih yerel aday paketi",
            "sourced_deneme_local_pilot": "AYT Tarih deneme paketi",
            None: "Kısa sentetik gezinme provası",
        }
        question_count = len(self.tasks())
        return {
            "title": titles[mode],
            "content_mode": mode,
            "question_count": question_count,
            "session_question_count": question_count,
        }

    def create(self, request: ExamCreate):
        self.cleanup()
        profile = next((item for item in PROFILES if item.id == request.profile_id), None)
        if profile is None:
            raise HTTPException(404, "Sınav profili bulunamadı")
        slot = next((item for item in profile.slots if item.id == request.slot_id), None)
        if slot is None:
            raise HTTPException(422, "Bu profile ait oturum seçin")
        if _load_catalog() is not None or request.pack_id is not None:
            resolved_pack_id, _, pack_title, tasks = resolve_pack_tasks(request.pack_id)
            checksum = _task_checksum(tasks)
        else:
            resolved_pack_id, pack_title = None, None
            tasks = self.tasks()
            checksum = self.bank_checksum()
        minutes = request.short_minutes if request.mode == "short" else slot.base_minutes + slot.extra_minutes
        started = self.now()
        payload = {
            "profile": profile.model_dump(), "slot": slot.model_dump(),
            "mode": request.mode, "duration_minutes": minutes,
            "started_at": started, "deadline": started + minutes * 60,
            "bank_checksum": checksum, "state": "active",
            "answers": {}, "flags": {}, "results": None,
            "coach_turns": {},
        }
        if resolved_pack_id is not None:
            payload["pack_id"] = resolved_pack_id
        if pack_title is not None:
            payload["pack_title"] = pack_title
        record = self.records.save(str(uuid4()), "exam", "exam-procedure", payload, 0)
        return self.public(record)

    def get(self, exam_id: str):
        record = self.records.get(exam_id)
        if record is None or "bank_checksum" not in record:
            raise HTTPException(404, "Prova bulunamadı")
        pack_id = record.get("pack_id")
        try:
            tasks = self._tasks_for_pack(pack_id)
        except HTTPException as error:
            if error.status_code == 404:
                raise HTTPException(409, "Soru bankası değişmiş; yeni prova başlatın") from error
            raise
        if record["bank_checksum"] != self._pack_checksum(pack_id) and (
            record["state"] != "finished"
            or pack_id is not None
            or record["bank_checksum"] != legacy_ai_task_checksum(tasks)
        ):
            raise HTTPException(409, "Soru bankası değişmiş; yeni prova başlatın")
        if record["state"] == "active" and self.now() >= record["deadline"]:
            return self.finish_record(record, "time_expired")
        return record

    def public(self, record: dict):
        pack_id = record.get("pack_id")
        if pack_id is not None:
            _, pack_mode, pack_title, tasks = resolve_pack_tasks(pack_id)
        else:
            tasks = self.tasks()
            pack_mode = active_pack_mode()
            pack_title = None
        notice = (
            f"{pack_title or 'Kaynaklı AYT Tarih denemesi'}: PDF kaynaklarına ve cevap anahtarına bağlı yerel çalışma paketi. "
            "Doğrulanmış MEB kanıtı bulunan sorularda kaynaklı koçluk açılır; kanıtsız sorularda koçluk güvenli biçimde kapalıdır. "
            "Aktif sınavda cevap anahtarı ve çözüm gösterilmez."
            if pack_mode == "sourced_deneme_local_pilot" else
            "81 soruluk yerel AYT Tarih pilotu; bazı soruların kaynak değerlendirmesi yapay zekâ ile yapılmıştır. "
            "Kaynak demeti doğrulanmamış sorularda koçluk açılmaz. Aktif sınavda cevap ve çözüm gösterilmez."
            if pack_mode == "ai_source_reviewed_local_pilot" else
            "İzin kaydı, kaynak checksum’ı ve MEB kanıt demetiyle doğrulanmış yerel AYT Tarih pilotu. "
            "Yalnız bu bilgisayardaki gösterim içindir; genel yayın veya resmî sınav eşdeğerliği iddiası değildir. "
            "Aktif sınavda cevap anahtarı, çözüm ve koçluk gösterilmez."
            if pack_mode == "licensed_local_pilot" else
            "Kaynak kataloğu ve checksum ile doğrulanmış özgün AYT Tarih paketi. "
            "Aktif sınavda cevap anahtarı, çözüm ve koçluk gösterilmez."
            if pack_mode == "original_120" else
            "Altı sentetik soruyla süre, okuyucu ve yanıt gezinmesi provasıdır. Resmî soru, tam müfredat denemesi veya gerçek sınavın birebir karşılığı değildir. 2026 profilleri sonraki yıllara uygulanmaz."
        )
        results = record.get("results")
        public_results = None if results is None else []
        for result in results or []:
            task = next((item for item in tasks if item["id"] == result["question_id"]), None)
            has_evidence = bool(task and _usable_evidence(task))
            revealed = bool(result["correct"] or record.get("answer_revealed", {}).get(result["question_id"]) or
                            (has_evidence and
                             record.get("coach_turns", {}).get(result["question_id"], 0) >= 8))
            reveal_answer_key_only = (not revealed and pack_mode == "sourced_deneme_local_pilot" and not has_evidence)
            public_results.append({"question_id": result["question_id"],
                                   "answered": result["answered"], "correct": result["correct"],
                                   "correct_answer": result["correct_answer"] if (revealed or reveal_answer_key_only) else None,
                                   "explanation": result["explanation"] if revealed else None,
                                   "coach_turns": record.get("coach_turns", {}).get(result["question_id"], 0),
                                   "coach_text": record.get("coach_messages", {}).get(result["question_id"]),
                                   "coach_history": record.get("coach_histories", {}).get(result["question_id"], []),
                                   "source_available": has_evidence,
                                   "source_opened": bool(record.get("source_opened", {}).get(result["question_id"])),
                                   "review_attempt": record.get("review_attempts", {}).get(result["question_id"]),
                                   "answer_visible": revealed or reveal_answer_key_only})
        # The incorrect selection is retained only for the post-exam coach.
        # Never include that server-side working state in public exam payloads.
        private_keys = {"coach_selections", "source_opened", "review_attempts", "answer_revealed"}
        visible_record = {key: value for key, value in record.items() if key not in private_keys}
        return {**visible_record, "results": public_results,
                "questions": [{"id": task["id"], "question": task["question"],
                               "choices": [{"id": f"option-{i+1}", "text": text} for i, text in enumerate(task["choices"])]}
                              for task in tasks],
                "server_now": self.now(),
                "notice": notice}

    def answer(self, exam_id: str, request: ExamAnswer):
        record = self.get(exam_id)
        if record["state"] != "active":
            raise HTTPException(409, "Prova bitmiş; yanıt değiştirilemez")
        task = next((item for item in self._tasks_for_pack(record.get("pack_id")) if item["id"] == request.question_id), None)
        if task is None:
            raise HTTPException(404, "Soru bulunamadı")
        if request.answer is not None and request.answer not in {f"option-{i+1}" for i in range(len(task["choices"]))}:
            raise HTTPException(422, "Geçerli bir seçenek seçin")
        return self.public(self.records.save(exam_id, "exam", "exam-procedure",
                          {**record, "answers": {**record["answers"], request.question_id: request.answer},
                           "flags": {**record["flags"], request.question_id: request.flagged}}, request.revision))

    def finish_record(self, record: dict, reason: str):
        results = []
        coach_selections = {}
        for task in self._tasks_for_pack(record.get("pack_id")):
            answer = record["answers"].get(task["id"])
            expected = f"option-{task['correct']+1}"
            if answer is not None and answer != expected:
                coach_selections[task["id"]] = answer
            results.append({"question_id": task["id"], "answered": answer is not None,
                            "correct": answer == expected, "correct_answer": task["choices"][task["correct"]],
                            "explanation": task["explanation"]})
        return self.records.save(record["id"], "exam", "exam-procedure",
                                 {**record, "state": "finished", "answers": {}, "flags": {}, "coach_selections": coach_selections,
                                  "results": results, "coach_turns": {}, "coach_messages": {},
                                  "finish_reason": reason, "finished_at": self.now()}, record["revision"])

    def finish(self, exam_id: str, revision: int):
        record = self.get(exam_id)
        if record["state"] == "finished":
            return self.public(record)
        if revision != record["revision"]:
            raise HTTPException(409, "Prova değişmiş; kaydı yeniden yükleyin")
        return self.public(self.finish_record(record, "submitted"))

    def _review_item(self, exam_id: str, question_id: str, revision: int):
        record = self.get(exam_id)
        if record["state"] != "finished":
            raise HTTPException(409, "İnceleme yalnız deneme tamamlandıktan sonra açılır")
        if revision != record["revision"]:
            raise HTTPException(409, "Prova değişmiş; kaydı yeniden yükleyin")
        task = next((item for item in self._tasks_for_pack(record.get("pack_id")) if item["id"] == question_id), None)
        result = next((item for item in record.get("results") or [] if item["question_id"] == question_id), None)
        if task is None or result is None:
            raise HTTPException(404, "Soru bulunamadı")
        return record, task, result

    def source(self, exam_id: str, question_id: str, revision: int) -> dict:
        record, task, _ = self._review_item(exam_id, question_id, revision)
        evidence = _usable_evidence(task)
        if not evidence:
            raise HTTPException(409, "Bu soru için doğrulanmış kaynak kartı yok")
        source_titles: dict[str, str] = dict(_MEB_SOURCE_TITLES)
        pack_path = self.pack_file_path(record.get("pack_id"))
        if pack_path is not None:
            try:
                pack = AytHistoryExamPack.model_validate_json(pack_path.read_bytes())
                source_titles.update({source.id: source.title for source in pack.sources})
            except (OSError, ValueError):
                raise HTTPException(409, "Kaynak paketi değişmiş; inceleme yenilenemedi") from None
        opened = {**record.get("source_opened", {}), question_id: True}
        updated = self.records.save(exam_id, "exam", "exam-procedure",
                                    {**record, "source_opened": opened}, revision)
        # Warm up vLLM APC KV-cache silently while the student reads/listens to the source card.
        evidence_text = "\n".join(f"{item.get('role', 'primary')}: {item['quote']}" for item in evidence)
        warmup_prefix_cache(
            CoachContext(
                question_id=question_id,
                question_text=task["question"],
                choice_text=None,
                section_title=task.get("topic", "AYT Tarih"),
                source_ids=[item["source_id"] for item in evidence],
                evidence=evidence_text,
                error_type="genel",
                source_card_opened=True,
                choices=tuple(task.get("choices") or ()),
            )
        )
        cards = [{"source_id": item["source_id"],
                  "source_title": source_titles.get(item["source_id"], item["source_id"]),
                  "page": item.get("page"),
                  "quote": item["quote"], "role": item.get("role", "primary")}
                 for item in evidence]
        return {"cards": cards, "exam": self.public(updated)}

    def retry(self, exam_id: str, question_id: str, request: ExamReviewRetry) -> dict:
        record, task, result = self._review_item(exam_id, question_id, request.revision)
        if result["correct"]:
            raise HTTPException(409, "Doğru yanıtlanan soruda yeniden deneme gerekmez")
        if question_id in record.get("review_attempts", {}):
            raise HTTPException(409, "Bu soru için yeniden deneme zaten kaydedildi")
        if question_id in record.get("answer_revealed", {}) or record.get("coach_turns", {}).get(question_id, 0) >= 8:
            raise HTTPException(409, "Çözüm açıldıktan sonra yeniden deneme kaydedilemez")
        options = {f"option-{i + 1}": choice for i, choice in enumerate(task["choices"])}
        if request.choice_id not in options:
            raise HTTPException(422, "Geçerli bir seçenek seçin")
        attempt = {"choice_id": request.choice_id, "choice_text": options[request.choice_id],
                   "reason": request.reason.strip(), "correct": request.choice_id == f"option-{task['correct'] + 1}"}
        updated = self.records.save(exam_id, "exam", "exam-procedure",
                                    {**record, "review_attempts": {**record.get("review_attempts", {}),
                                                                    question_id: attempt}}, request.revision)
        return self.public(updated)

    def reveal(self, exam_id: str, question_id: str, revision: int) -> dict:
        record, task, _ = self._review_item(exam_id, question_id, revision)
        if not _usable_evidence(task):
            raise HTTPException(409, "Doğrulanmış kaynak olmadan açıklama açılamaz")
        updated = self.records.save(exam_id, "exam", "exam-procedure",
                                    {**record, "answer_revealed": {**record.get("answer_revealed", {}),
                                                                    question_id: True}}, revision)
        return self.public(updated)

    def coach(self, exam_id: str, question_id: str, request: ExamCoachTurn) -> dict:
        """Post-exam, source-bound deterministic coaching; unavailable during an exam."""
        record = self.get(exam_id)
        if record["state"] != "finished":
            raise HTTPException(409, "Koçluk yalnız deneme tamamlandıktan sonra açılır")
        if request.revision != record["revision"]:
            raise HTTPException(409, "Prova değişmiş; kaydı yeniden yükleyin")
        task = next((item for item in self._tasks_for_pack(record.get("pack_id")) if item["id"] == question_id), None)
        result = next((item for item in record.get("results") or [] if item["question_id"] == question_id), None)
        if task is None or result is None:
            raise HTTPException(404, "Soru bulunamadı")
        evidence = _usable_evidence(task)
        source_ids = [item["source_id"] for item in evidence]
        if result["correct"]:
            raise HTTPException(409, "Doğru yanıt için yanlış soru koçluğu açılmaz")
        if not evidence:
            return {"reply": {"stage": "source_unavailable", "turn": 0,
                    "text": "Bu soru için onaylı kaynak kanıtı yok; kaynaklı koçluk ve çözüm açılmadı.",
                    "source_ids": [], "can_reveal_explanation": False,
                    # A fixed exam item without a verified bundle must not
                    # silently fall through to an ad-hoc corpus search.
                    "evidence_route": "insufficient_evidence",
                    "retrieval_performed": False}, "exam": self.public(record)}
        current_turn = record.get("coach_turns", {}).get(question_id, 0)
        if request.turn != current_turn + 1:
            raise HTTPException(409, "Koçluk adımları sırayla açılmalı")
        if request.turn >= 2 and not request.learner_response.strip():
            raise HTTPException(422, "Koça göndermeden önce sorunu veya düşünceni yaz ya da söyle")
        selected = (record.get("review_attempts", {}).get(question_id) or {}).get("choice_id") or record.get("coach_selections", {}).get(question_id)
        choice_ids = [f"option-{i + 1}" for i in range(len(task["choices"]))]
        choice_text = task["choices"][choice_ids.index(selected)] if selected in choice_ids else None
        evidence_by_role: dict[str, str] = {}
        for item in evidence:
            role = item.get("role", "primary")
            quote = item["quote"].strip()
            evidence_by_role[role] = "\n".join(part for part in (evidence_by_role.get(role), quote) if part)
        evidence_text = "\n".join(f"{role}: {quote}" for role, quote in evidence_by_role.items())
        learner_response = request.learner_response or (record.get("review_attempts", {}).get(question_id) or {}).get("reason", "")
        coach_histories = dict(record.get("coach_histories", {}))
        prior_history = list(coach_histories.get(question_id, []))
        from .deepseek_exam_coach import hint, teach, wants_explanation
        # Real-teacher switch: exam is already finished, so a stuck learner is taught, not quizzed again.
        explain_mode = wants_explanation(learner_response) or request.turn >= 4
        correct_letter = "ABCDE"[task["correct"]]
        context = CoachContext(
            question_id=question_id,
            question_text=task["question"],
            choice_text=choice_text,
            section_title=task.get("topic", "AYT Tarih"),
            source_ids=source_ids,
            evidence=evidence_text,
            error_type="genel",
            evidence_by_role=evidence_by_role,
            source_card_opened=bool(record.get("source_opened", {}).get(question_id)),
            conversation=prior_history,
            choices=tuple(task.get("choices") or ()),
            contrast_evidence=evidence_by_role.get("contrast"),
            correct_letter=correct_letter,
            response_mode="direct_explanation" if explain_mode else "guided_retry",
        )
        stage_prev = None if request.turn == 1 else "ipucu_ver"
        reply = build_coach_reply(
            context,
            stage_prev,
            learner_response,
            False,
            None,
            None,
            None,
        )
        text = reply.student_prompt
        # Prevent deterministic fallback from repeating the exact same prompt on turns 2..8
        if request.turn >= 2 and prior_history and reply.provider != "local_llm":
            prev_coach_texts = {item.get("content", "").strip() for item in prior_history if item.get("role") == "Koç"}
            if text.strip() in prev_coach_texts:
                primary_quote = (evidence_by_role.get("primary") or next((item["quote"] for item in evidence), "")).strip()
                clean_quote = " ".join(primary_quote.replace("•", " ").split())
                short_quote = clean_quote[:240].rsplit(" ", 1)[0] + ("…" if len(clean_quote) > 240 else "")
                if request.turn == 2 and short_quote:
                    text = f"MEB kaynağındaki ilgili ipucu şöyle: \"{short_quote}\" Bu bilgiyi soru köküyle eşleştirdiğinde hangi şık öne çıkıyor?"
                elif request.turn == 3 and choice_text:
                    text = f"Seçtiğin \"{choice_text}\" ifadesiyle MEB kaynağındaki bilgiyi karşılaştıralım: kaynak hangi temel kavrama veya olaya işaret ediyor?"
                else:
                    text = "İstersen 'Kaynak kanıtı' sekmesinden MEB metnini dinleyebilir ya da 'Yeniden dene' sekmesinden başka bir şık seçip deneyebilirsin."
        provider = "local"
        external_requested = bool(request.external_coach_consent)
        external_fallback_reason: str | None = None
        provider_detail_override: str | None = None
        if external_requested:
            generated = (teach(context, learner_response, task["correct"]) if explain_mode
                         else hint(context, learner_response, task["choices"][task["correct"]]))
            if generated:
                text = generated
                provider = "deepseek"
            else:
                external_fallback_reason = "deepseek_unavailable_or_rejected"
        if explain_mode and provider != "deepseek" and reply.provider != "local_llm" and (task.get("explanation") or "").strip():
            # Reviewed, source-bound explanation: never the same riddle again.
            text = (f"Doğru cevap {correct_letter} şıkkı: {task['choices'][task['correct']]}. "
                    f"{task['explanation'].strip()} İstersen Kaynak kanıtı sekmesinden MEB metnini dinleyebilirsin.")
            provider_detail_override = "reviewed_explanation"
        provider_detail = "deepseek" if provider == "deepseek" else (provider_detail_override or reply.provider)
        coach_selections = dict(record.get("coach_selections", {}))
        next_history = [*prior_history]
        if learner_response.strip():
            next_history.append({"role": "Öğrenci", "content": learner_response.strip()})
        next_history.append({"role": "Koç", "content": text, "provider": provider_detail})
        coach_histories[question_id] = next_history[-16:]
        updated = self.records.save(exam_id, "exam", "exam-procedure",
                                    {**record, "coach_turns": {**record.get("coach_turns", {}),
                                                               question_id: request.turn},
                                     # A taught answer is a revealed answer: retry stays blocked, first score untouched.
                                     "answer_revealed": ({**record.get("answer_revealed", {}), question_id: True}
                                                         if explain_mode else record.get("answer_revealed", {})),
                                     "coach_selections": coach_selections,
                                     "coach_histories": coach_histories,
                                     "coach_messages": {**record.get("coach_messages", {}),
                                                        question_id: text}}, record["revision"])
        prewarm_history_speech_async(text)
        return {"reply": {"stage": reply.stage, "turn": request.turn,
                "text": text, "source_ids": source_ids, "strategy": reply.strategy,
                "provider": provider,
                "provider_detail": provider_detail,
                "external_requested": external_requested,
                "external_fallback_reason": external_fallback_reason,
                "learner_signal": reply.learner_signal, "can_reveal_explanation": reply.can_reveal_explanation,
                # Evidence came from the checksum-bound question package. It
                # was not selected by the answer key at request time and no
                # dense/BM25 retrieval ran for this fixed item.
                "evidence_route": "preverified_bundle_lookup",
                "retrieval_performed": False},
                "exam": self.public(updated)}

    def remove(self, exam_id: str, revision: int):
        # Do not use get(): expiry must not increment the revision before deletion.
        record = self.records.get(exam_id)
        if record is None or "bank_checksum" not in record:
            raise HTTPException(404, "Prova bulunamadı")
        from sqlalchemy import delete

        from .learning_operations import LearningRecord
        with self.records.sessions() as session:
            result = session.execute(delete(LearningRecord).where(
                LearningRecord.id == exam_id, LearningRecord.revision == revision))
            if result.rowcount != 1:
                raise HTTPException(409, "Prova değişmiş; kaydı yeniden yükleyin")
            session.commit()

    def cleanup(self):
        """Expire abandoned answers and remove exam records after seven days.

        Called on exam use and by the scheduled maintenance command. No learner
        answers or pilot records are printed or exported by maintenance.
        """
        removed = 0
        expired = 0
        for record in self.records.list("exam"):
            try:
                if self.now() - record["started_at"] >= 7 * 86400:
                    self.remove(record["id"], record["revision"])
                    removed += 1
                elif record["state"] == "active" and self.now() >= record["deadline"]:
                    # Source revisions may have changed since the session was started.
                    try:
                        current_checksum = self._pack_checksum(record.get("pack_id"))
                    except HTTPException:
                        current_checksum = None
                    if current_checksum and record["bank_checksum"] == current_checksum:
                        self.finish_record(record, "time_expired")
                    else:
                        self.records.save(record["id"], "exam", "exam-procedure",
                            {**record, "state": "finished", "answers": {}, "flags": {},
                             "results": [], "finish_reason": "bank_changed", "finished_at": self.now()},
                            record["revision"])
                    expired += 1
            except HTTPException as error:
                if error.status_code != 409:
                    raise
                # A concurrent save/delete won; the next maintenance pass retries.
        return {"removed": removed, "expired": expired}

    def progress_summary(self) -> dict:
        """Aggregate finished exam sessions into an accessible student progress & mistake-notebook report."""
        sessions_out = []
        by_pack: dict[str, dict] = {}
        mistakes_map: dict[str, dict] = {}
        total_questions = 0
        total_answered = 0
        total_correct = 0
        total_wrong = 0
        total_blank = 0
        active_sessions = 0

        task_cache: dict[str | None, dict[str, dict]] = {}

        def _task_index(pack_id: str | None) -> dict[str, dict]:
            if pack_id not in task_cache:
                try:
                    task_cache[pack_id] = {t["id"]: t for t in self._tasks_for_pack(pack_id)}
                except HTTPException:
                    task_cache[pack_id] = {}
            return task_cache[pack_id]

        records = sorted(
            self.records.list("exam"),
            key=lambda r: float(r.get("finished_at") or r.get("started_at") or 0),
            reverse=True,
        )

        for record in records:
            if record.get("state") == "active":
                active_sessions += 1
                continue
            results = record.get("results") or []
            if not results:
                continue
            pack_id = record.get("pack_id") or "default"
            pack_title = record.get("pack_title") or "AYT Tarih Denemesi"
            idx = _task_index(record.get("pack_id"))

            s_total = len(results)
            s_correct = sum(1 for r in results if r.get("correct"))
            s_answered = sum(1 for r in results if r.get("answered"))
            s_wrong = s_answered - s_correct
            s_blank = s_total - s_answered
            s_acc = round((s_correct / s_total) * 100) if s_total else 0

            total_questions += s_total
            total_answered += s_answered
            total_correct += s_correct
            total_wrong += s_wrong
            total_blank += s_blank

            sessions_out.append({
                "exam_id": record["id"],
                "pack_id": pack_id,
                "pack_title": pack_title,
                "finished_at": record.get("finished_at") or record.get("started_at"),
                "total": s_total,
                "correct": s_correct,
                "wrong": s_wrong,
                "blank": s_blank,
                "accuracy_pct": s_acc,
            })

            grp = by_pack.setdefault(
                pack_id,
                {"pack_id": pack_id, "title": pack_title, "attempts": 0, "total": 0, "correct": 0, "wrong": 0, "blank": 0},
            )
            grp["attempts"] += 1
            grp["total"] += s_total
            grp["correct"] += s_correct
            grp["wrong"] += s_wrong
            grp["blank"] += s_blank

            for item in results:
                if item.get("correct"):
                    continue
                qid = item.get("question_id", "")
                task = idx.get(qid, {})
                qtext = str(task.get("question") or "").replace("\n", " ").strip()
                topic = str(task.get("topic") or pack_title)
                m = mistakes_map.get(qid)
                if m is None:
                    mistakes_map[qid] = {
                        "question_id": qid,
                        "pack_id": pack_id,
                        "pack_title": pack_title,
                        "topic": topic,
                        "question_preview": qtext[:160] + ("…" if len(qtext) > 160 else ""),
                        "miss_count": 1,
                        "was_blank": not bool(item.get("answered")),
                        "search_hint": " ".join(w for w in qtext.split()[:6] if len(w) >= 4)[:50] or topic,
                    }
                else:
                    m["miss_count"] += 1

        pack_stats = []
        for grp in by_pack.values():
            acc = round((grp["correct"] / grp["total"]) * 100) if grp["total"] else 0
            level = "Güçlü" if acc >= 80 else ("Gelişiyor" if acc >= 55 else "Tekrar Gerekli")
            pack_stats.append({**grp, "accuracy_pct": acc, "level": level})
        pack_stats.sort(key=lambda x: (x["accuracy_pct"], -x["total"]))

        mistakes = sorted(mistakes_map.values(), key=lambda x: -x["miss_count"])[:20]
        overall_acc = round((total_correct / total_questions) * 100) if total_questions else 0

        if not sessions_out:
            spoken_summary = (
                "Henüz tamamladığın bir AYT Tarih denemesi yok. "
                "Ana menüden denemeyi açıp ilk testini çözdüğünde başarı yüzden, güçlü alanların ve tekrar listen burada oluşacak."
            )
        else:
            weakest = pack_stats[0] if pack_stats else None
            strongest = pack_stats[-1] if pack_stats else None
            parts = [
                f"Şimdiye kadar {len(sessions_out)} deneme oturumu ve toplam {total_questions} soru tamamladın.",
                f"Genel başarın yüzde {overall_acc}; {total_correct} doğru, {total_wrong} yanlış ve {total_blank} boş yanıtın var.",
            ]
            if strongest and len(pack_stats) > 1:
                parts.append(f"En güçlü alanın yüzde {strongest['accuracy_pct']} ile {strongest['title']}.")
            if weakest and weakest["accuracy_pct"] < 80:
                parts.append(f"Öncelikli tekrar alanın yüzde {weakest['accuracy_pct']} ile {weakest['title']}.")
            if mistakes:
                parts.append(f"Hata defterinde tekrar etmen gereken {len(mistakes)} soru bulunuyor.")
            spoken_summary = " ".join(parts)

        return {
            "completed_exams": len(sessions_out),
            "active_exams": active_sessions,
            "total_questions": total_questions,
            "total_answered": total_answered,
            "total_correct": total_correct,
            "total_wrong": total_wrong,
            "total_blank": total_blank,
            "overall_accuracy_pct": overall_acc,
            "pack_stats": pack_stats,
            "recent_sessions": sessions_out[:10],
            "mistake_notebook": mistakes,
            "spoken_summary": spoken_summary,
        }
