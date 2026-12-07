"""Otomatik puanlama (P02-T05, 02 §5).

`score_item(item, response)` her item tipi için puanı hesaplar. Bozuk veya yanlış
biçimdeki cevaplar hata fırlatmaz, boş cevap gibi 0 puan alır.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Any

from app.attempts.scoring.text import contains_keyword, levenshtein, normalize, tokens_match
from app.content.schema import (
    CategoryItem,
    GapSelectItem,
    MatchItem,
    OpenTextItem,
    OrderItem,
    ShortAnswerItem,
    SingleChoiceItem,
    SpeechItem,
    TextSelectItem,
)


@dataclass
class ItemScore:
    points: int
    max_points: int
    needs_review: bool = False

    @property
    def is_correct(self) -> bool:
        return self.max_points > 0 and self.points == self.max_points


def _as_str(v: Any) -> str | None:
    return v if isinstance(v, str) else None


def _as_dict(v: Any) -> dict[str, str]:
    if not isinstance(v, dict):
        return {}
    return {k: val for k, val in v.items() if isinstance(k, str) and isinstance(val, str)}


def _as_list(v: Any) -> list[str]:
    if not isinstance(v, list):
        return []
    return [x for x in v if isinstance(x, str)]


def score_single_choice(item: SingleChoiceItem, response: Any) -> ItemScore:
    return ItemScore(int(_as_str(response) == item.answer), 1)


def score_keyed(answer: dict[str, str], response: Any) -> int:
    """gap_select ve category: doğru anahtar başına 1."""
    resp = _as_dict(response)
    return sum(1 for k, v in answer.items() if resp.get(k) == v)


def order_rows_ok(response: list[str], answer: list[str]) -> list[bool]:
    """Her parça için: doğru yerde mi VEYA bir komşusuyla doğru ikili mi oluşturuyor?

    Arayüzdeki yeşil/kırmızı renklendirme de aynı kuralı kullanır, böylece
    puan = yeşil satır sayısı olur (web/src/components/items/order.tsx).
    """
    pairs = set(zip(answer, answer[1:], strict=False))
    n = len(response)

    def pair_ok(i: int) -> bool:
        return 0 <= i < n - 1 and (response[i], response[i + 1]) in pairs

    return [response[i] == answer[i] or pair_ok(i) or pair_ok(i - 1) for i in range(n)]


def score_order(item: OrderItem, response: Any) -> ItemScore:
    """Doğru konumlanan parça başına 1 (5 parça = 5 puan).

    Cevap parçaların tam bir permütasyonu değilse (eksik, tekrar, bilinmeyen) 0 puan.
    """
    resp = _as_list(response)
    if len(resp) != len(item.answer) or set(resp) != set(item.answer):
        return ItemScore(0, item.max_points())
    return ItemScore(sum(order_rows_ok(resp, item.answer)), item.max_points())


def score_match(item: MatchItem, response: Any) -> ItemScore:
    """Doğru eşleşme başına 1. Birden çok hedefe verilen seçenek hiçbirinde puan almaz."""
    resp = _as_dict(response)
    used = Counter(resp.values())
    points = sum(1 for t, o in item.answer.items() if resp.get(t) == o and used[o] == 1)
    return ItemScore(points, item.max_points())


def score_text_select(item: TextSelectItem, response: Any) -> ItemScore:
    """Doğru işaret başına 1; fazla işaret cezası: puan = doğru − fazla (en az 0)."""
    selected = set(_as_list(response))
    answer = set(item.answer)
    correct = len(selected & answer)
    extra = len(selected - answer)
    return ItemScore(max(0, correct - extra), item.max_points())


def score_short_answer(item: ShortAnswerItem, response: Any) -> ItemScore:
    """02 §5.1: normalleştirme, kabul listesi, anahtar kelimeler, Levenshtein ≤ 1."""
    text = _as_str(response) or ""
    tokens = normalize(text).split()
    if not tokens:
        return ItemScore(0, 1)

    if item.max_words and len(tokens) > item.max_words * 2:
        return ItemScore(0, 1, needs_review=True)  # çok uzun: muhtemelen kopyala-yapıştır

    if any(tokens_match(tokens, normalize(a).split()) for a in item.accepted):
        return ItemScore(1, 1)

    has_keywords = bool(item.keywords_all or item.keywords_any)
    all_ok = all(contains_keyword(tokens, k) for k in item.keywords_all)
    any_ok = not item.keywords_any or any(contains_keyword(tokens, k) for k in item.keywords_any)
    if has_keywords and all_ok and any_ok:
        too_long = item.max_words is not None and len(tokens) > item.max_words
        # Doğru bilgi var ama sınır aşılmış: puan verilir, kontrol için işaretlenir.
        return ItemScore(1, 1, needs_review=too_long)

    # Belirsiz durum: yanlış sayılır ama "manuel kontrol" işaretlenir (02 §5.1-4).
    joined = " ".join(tokens)
    close = any(levenshtein(joined, normalize(a)) <= 2 for a in item.accepted)
    partial = any(contains_keyword(tokens, k) for k in [*item.keywords_all, *item.keywords_any])
    return ItemScore(0, 1, needs_review=close or partial)


def score_item(item, response: Any) -> ItemScore:
    match item:
        case SingleChoiceItem():
            return score_single_choice(item, response)
        case GapSelectItem():
            return ItemScore(score_keyed(item.answer, response), item.max_points())
        case CategoryItem():
            return ItemScore(score_keyed(item.answer, response), item.max_points())
        case OrderItem():
            return score_order(item, response)
        case MatchItem():
            return score_match(item, response)
        case TextSelectItem():
            return score_text_select(item, response)
        case ShortAnswerItem():
            return score_short_answer(item, response)
        case OpenTextItem() | SpeechItem():
            return ItemScore(0, 0)  # P04/P05: KI değerlendirmesi
    raise TypeError(f"bilinmeyen item tipi: {type(item).__name__}")  # pragma: no cover


def solution_for(item) -> Any:
    """Alıştırma modunda gösterilecek doğru cevap."""
    match item:
        case ShortAnswerItem():
            return item.accepted or item.keywords_all
        case OpenTextItem() | SpeechItem():
            return None
        case _:
            return item.answer
