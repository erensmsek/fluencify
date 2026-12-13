"""Görev tipine özgü kurallar (docs/02-icerik-modeli-ve-mufredat.md §4, §4b, §6).

`check_task_rules(task)` iki liste döner:
- errors: içerik yüklenemez (yanlış item tipi/sayısı, seçenek sayısı ...)
- warnings: içerik yüklenir ama gözden geçirilmeli (metin uzunluğu ±%10 dışında, süre farklı)

"Puanlanan birim" (unit): bir görevin en yüksek puanı. Örnek: LES-1 tek bir `gap_select`
item'ında 5 boşluktur → 5 birim. LES-2'de 5 parça sıralanır → parça başına 1 → 5 birim.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.content.schema import (
    CategoryItem,
    ExamFormat,
    GapSelectItem,
    MatchItem,
    OrderItem,
    SingleChoiceItem,
    Skill,
    StimulusKind,
    Task,
)


@dataclass(frozen=True)
class Rule:
    name: str  # Almanca görev adı (arayüzde de kullanılır)
    skill: Skill
    exam_format: ExamFormat | None
    item_types: frozenset[str]
    units: int | None = None  # puanlanan birim sayısı (tam)
    item_count: int | None = None  # item sayısı (tam), ör. Schreiben: 1
    choice_options: int | None = None  # single_choice / gap_select seçenek sayısı
    match_options: int | None = None  # match: toplam seçenek sayısı
    categories: int | None = None  # category: kategori sayısı
    words: tuple[int, int] | None = None  # metin/transkript kelime aralığı
    work_seconds: int | None = None
    listen_count: int | None = None  # dinleme sayısı (tam); None = kural yok
    fixed_options: tuple[str, ...] | None = None  # single_choice: seçenek metinleri sabit (sırayla)
    extra: dict = field(default_factory=dict)


L, H, S, P = Skill.LESEN, Skill.HOEREN, Skill.SCHREIBEN, Skill.SPRECHEN
D, PB = ExamFormat.DIGITAL, ExamFormat.PAPIER


def _t(*types: str) -> frozenset[str]:
    return frozenset(types)


RULES: dict[str, Rule] = {
    # ---------------------------------------------------------------- dijital: Lesen
    "LES-1": Rule(
        "Lückentext ergänzen",
        L,
        D,
        _t("gap_select"),
        units=5,
        choice_options=4,
        words=(150, 200),
        work_seconds=240,
    ),
    "LES-2": Rule(
        "Textabschnitte ordnen", L, D, _t("order"), units=5, words=(100, 150), work_seconds=300
    ),
    "LES-3": Rule(
        "Multiple-Choice",
        L,
        D,
        _t("single_choice"),
        units=7,
        choice_options=4,
        words=(600, 680),
        work_seconds=900,
    ),
    "LES-4": Rule(
        "Sprachhandlungen zuordnen",
        L,
        D,
        _t("match"),
        units=4,
        match_options=8,
        words=(220, 270),
        work_seconds=360,
    ),
    "LES-5": Rule(
        "Aussagen Kategorien zuordnen",
        L,
        D,
        _t("category"),
        units=7,
        categories=4,
        words=(320, 370),
        work_seconds=540,
    ),
    "LES-6": Rule(
        "Aussagen einem Begriffspaar zuordnen",
        L,
        D,
        _t("match"),
        units=4,
        match_options=8,
        words=(280, 320),
        work_seconds=420,
    ),
    "LES-7": Rule(
        "Fehler in Zusammenfassung erkennen",
        L,
        D,
        _t("text_select"),
        units=3,
        words=(200, 250),
        work_seconds=420,
    ),
    # ---------------------------------------------------------------- dijital: Hören
    "HOE-1": Rule(
        "Kurzantwort: Übersicht ergänzen", H, D, _t("short_answer"), units=5, words=(400, 500)
    ),
    "HOE-2": Rule(
        "Kurzantwort: Textstellen zu Begriffspaar notieren",
        H,
        D,
        _t("short_answer"),
        units=4,
        words=(300, 400),
    ),
    "HOE-3": Rule(
        "Fehler in Zusammenfassung erkennen", H, D, _t("text_select"), units=2, words=(400, 500)
    ),
    "HOE-4": Rule(
        "Aussagen Personen zuordnen", H, D, _t("category"), units=6, categories=4, words=(400, 550)
    ),
    "HOE-5": Rule(
        "Kurzantwort: Gliederungspunkte ergänzen",
        H,
        D,
        _t("short_answer"),
        units=4,
        words=(300, 450),
    ),
    "HOE-6": Rule(
        "Multiple-Choice", H, D, _t("single_choice"), units=5, choice_options=4, words=(400, 500)
    ),
    "HOE-7": Rule(
        "Laut- und Schriftbild abgleichen", H, D, _t("text_select"), units=4, words=(80, 120)
    ),
    # ---------------------------------------------------------------- dijital: Schreiben
    "SCH-1": Rule(
        "Argumentativen Text schreiben", S, D, _t("open_text"), item_count=1, work_seconds=1800
    ),
    "SCH-2": Rule(
        "Informationen aus Lesetext und Grafik zusammenfassen",
        S,
        D,
        _t("open_text"),
        item_count=1,
        words=(250, 300),
        work_seconds=1800,
    ),
    # ---------------------------------------------------------------- dijital: Sprechen
    "SPR-1": Rule("Rat geben", P, D, _t("speech"), item_count=1),
    "SPR-2": Rule("Optionen abwägen", P, D, _t("speech"), item_count=1),
    "SPR-3": Rule("Text zusammenfassen", P, D, _t("speech"), item_count=1, words=(250, 300)),
    "SPR-4": Rule("Informationen abgleichen und Stellung nehmen", P, D, _t("speech"), item_count=1),
    "SPR-5": Rule("Thema präsentieren", P, D, _t("speech"), item_count=1),
    "SPR-6": Rule("Argumente wiedergeben und Stellung nehmen", P, D, _t("speech"), item_count=1),
    "SPR-7": Rule("Maßnahmen kritisieren", P, D, _t("speech"), item_count=1),
    # ---------------------------------------------------------------- kâğıt tabanlı (P16)
    # Kaynak: docs/research/02-papierbasierter-testdaf-analizi.md (P16-T01'de teyit edildi).
    # Kâğıt sürümde süre bölüm başınadır (PAPIER_SECTIONS); görev başına work_seconds yok.
    "LV-1": Rule("Leseverstehen 1: Zuordnung", L, PB, _t("match"), units=10),
    "LV-2": Rule(
        "Leseverstehen 2: Multiple-Choice",
        L,
        PB,
        _t("single_choice"),
        units=10,
        choice_options=3,  # ⚠️ Modelltest PDF'inden teyit bekliyor (araştırma §3)
    ),
    "LV-3": Rule(
        "Leseverstehen 3: Ja / Nein / Text sagt dazu nichts",
        L,
        PB,
        _t("single_choice"),
        units=10,
        choice_options=3,
        fixed_options=("Ja", "Nein", "Text sagt dazu nichts"),
    ),
    "HV-1": Rule(
        "Hörverstehen 1: Kurzantworten", H, PB, _t("short_answer"), units=8, listen_count=1
    ),
    "HV-2": Rule(
        "Hörverstehen 2: Richtig / Falsch",
        H,
        PB,
        _t("single_choice"),
        units=10,
        choice_options=2,
        listen_count=1,
        fixed_options=("Richtig", "Falsch"),
    ),
    "HV-3": Rule(
        "Hörverstehen 3: Kurzantworten", H, PB, _t("short_answer"), units=7, listen_count=2
    ),
    "SA-1": Rule("Schriftlicher Ausdruck", S, PB, _t("open_text"), item_count=1, work_seconds=3600),
    **{
        f"MA-{n}": Rule(f"Mündlicher Ausdruck {n}", P, PB, _t("speech"), item_count=1)
        for n in range(1, 8)
    },
}

# Genel alıştırma tipleri (§6): sürümden bağımsız, sayı kuralı yok.
_ALL = _t(
    "single_choice",
    "gap_select",
    "order",
    "match",
    "category",
    "text_select",
    "short_answer",
    "open_text",
    "speech",
)
GENERIC: dict[str, Rule] = {
    "GEN-MC": Rule("Multiple-Choice-Übung", Skill.GRAMMATIK, None, _t("single_choice")),
    "GEN-GAP": Rule("Lückentext-Übung", Skill.GRAMMATIK, None, _t("gap_select", "short_answer")),
    "GEN-ORDER": Rule("Reihenfolge-Übung", Skill.GRAMMATIK, None, _t("order")),
    "GEN-MATCH": Rule("Zuordnungsübung", Skill.WORTSCHATZ, None, _t("match", "category")),
    "GEN-READ": Rule("Leseübung", Skill.LESEN, None, _ALL - {"open_text", "speech"}),
    "GEN-LISTEN": Rule("Hörübung", Skill.HOEREN, None, _ALL - {"open_text", "speech"}),
    "GEN-DICTATION": Rule("Diktat", Skill.HOEREN, None, _t("short_answer")),
    "GEN-WRITE": Rule("Schreibübung", Skill.SCHREIBEN, None, _t("open_text")),
    "GEN-SPEAK": Rule("Sprechübung", Skill.SPRECHEN, None, _t("speech")),
}

ALL_RULES: dict[str, Rule] = {**RULES, **GENERIC}


@dataclass(frozen=True)
class PapierSection:
    """Kâğıt sürümde bir sınav bölümü: tek süre, sonunda cevap kâğıdına aktarma (P16-T04)."""

    name: str
    task_types: tuple[str, ...]
    section_seconds: int  # bölümün toplam süresi (aktarma dahil)
    transfer_seconds: int  # bölüm sonunda Antwortbogen'a aktarma süresi
    items: int | None = None  # bölümdeki toplam puanlanan birim


# Resmi "Aufbau des papierbasierten TestDaF" sayfası (2026-12-13'te teyit edildi).
PAPIER_SECTIONS: dict[Skill, PapierSection] = {
    L: PapierSection("Leseverstehen", ("LV-1", "LV-2", "LV-3"), 3600, 600, items=30),
    H: PapierSection("Hörverstehen", ("HV-1", "HV-2", "HV-3"), 2400, 600, items=25),
    S: PapierSection("Schriftlicher Ausdruck", ("SA-1",), 3600, 0),
    P: PapierSection("Mündlicher Ausdruck", tuple(f"MA-{n}" for n in range(1, 8)), 2100, 0),
}

_WORD = re.compile(r"[A-Za-zÄÖÜäöüß0-9]+(?:[-'][A-Za-zÄÖÜäöüß0-9]+)*")


def count_words(text: str) -> int:
    return len(_WORD.findall(re.sub(r"\{\{[^}]+\}\}", " ", text)))


def _material_words(task: Task) -> int:
    """Görevin okuma/dinleme materyalinin kelime sayısı.

    Metin, transkript, boşluklu metin ve sıralanan parçalar (LES-2: sabit metin başı + 5 parça).
    """
    total = 0
    for s in task.stimulus:
        if s.kind == StimulusKind.TEXT and s.body:
            total += count_words(s.body)
        elif s.kind in (StimulusKind.AUDIO, StimulusKind.VIDEO) and s.transcript:
            total += count_words(s.transcript)
    for i in task.items:
        if isinstance(i, GapSelectItem):
            total += count_words(i.text)
        elif isinstance(i, OrderItem):
            total += sum(count_words(p.text) for p in i.parts)
    return total


def check_task_rules(task: Task) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    rule = ALL_RULES.get(task.task_type)
    if rule is None:
        return [f"bilinmeyen task_type '{task.task_type}' (bkz. 02 §4, §4b, §6)"], []

    generic = task.task_type in GENERIC
    if generic:
        if task.exam_format is not None:
            errors.append(f"{task.task_type} sürümden bağımsızdır: exam_format boş olmalı")
    else:
        if task.skill != rule.skill:
            errors.append(
                f"{task.task_type} için skill '{rule.skill}' olmalı (şu an '{task.skill}')"
            )
        if task.exam_format != rule.exam_format:
            errors.append(
                f"{task.task_type} için exam_format '{rule.exam_format}' olmalı "
                f"(şu an '{task.exam_format}')"
            )

    wrong_types = sorted({i.type for i in task.items} - rule.item_types)
    if wrong_types:
        errors.append(
            f"{task.task_type} bu item tiplerini kabul etmez: {', '.join(wrong_types)} "
            f"(izin verilen: {', '.join(sorted(rule.item_types))})"
        )
        return errors, warnings  # sayılar anlamsız olur

    if rule.item_count is not None and len(task.items) != rule.item_count:
        errors.append(
            f"{task.task_type}: tam {rule.item_count} item olmalı ({len(task.items)} var)"
        )

    if rule.units is not None and task.max_score() != rule.units:
        errors.append(
            f"{task.task_type}: {rule.units} puanlanan birim olmalı ({task.max_score()} var). "
            "Birim: soru, boşluk, eşleştirme hedefi, ifade veya sıralanan parça."
        )

    for item in task.items:
        if rule.choice_options is not None:
            if isinstance(item, SingleChoiceItem) and len(item.options) != rule.choice_options:
                errors.append(
                    f"item {item.id}: {rule.choice_options} seçenek olmalı ({len(item.options)} var)"
                )
            if isinstance(item, GapSelectItem):
                for g in item.gaps:
                    if len(g.options) != rule.choice_options:
                        errors.append(
                            f"item {item.id}, boşluk {g.id}: {rule.choice_options} seçenek olmalı "
                            f"({len(g.options)} var)"
                        )
        if (
            rule.fixed_options is not None
            and isinstance(item, SingleChoiceItem)
            and len(item.options) == len(rule.fixed_options)
        ):
            texts = tuple(o.text.strip() for o in item.options)
            if texts != rule.fixed_options:
                errors.append(
                    f"item {item.id}: seçenekler sırayla "
                    f"{' / '.join(rule.fixed_options)} olmalı ({' / '.join(texts)} var)"
                )
        if (
            rule.match_options is not None
            and isinstance(item, MatchItem)
            and len(item.options) != rule.match_options
        ):
            errors.append(
                f"item {item.id}: {rule.match_options} seçenek olmalı ({len(item.options)} var)"
            )
        if (
            rule.categories is not None
            and isinstance(item, CategoryItem)
            and len(item.categories) != rule.categories
        ):
            errors.append(
                f"item {item.id}: {rule.categories} kategori olmalı ({len(item.categories)} var)"
            )

    if rule.listen_count is not None and (task.timing.listen_count or 1) != rule.listen_count:
        errors.append(
            f"{task.task_type}: listen_count {rule.listen_count} olmalı "
            f"(şu an {task.timing.listen_count or 1})"
        )

    if rule.words is not None:
        lo, hi = rule.words
        n = _material_words(task)
        if n < lo * 0.9 or n > hi * 1.1:
            warnings.append(f"{task.task_type}: metin {n} kelime, beklenen {lo}–{hi} (±%10)")

    if (
        rule.work_seconds is not None
        and task.timing.work_seconds is not None
        and task.timing.work_seconds != rule.work_seconds
    ):
        warnings.append(
            f"{task.task_type}: work_seconds {task.timing.work_seconds}, sınavdaki süre {rule.work_seconds}"
        )

    return errors, warnings


def task_type_name(code: str) -> str | None:
    rule = ALL_RULES.get(code)
    return rule.name if rule else None
