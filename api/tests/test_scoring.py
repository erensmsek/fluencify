"""Otomatik puanlama (P02-T05): her item tipi ve uç durumlar."""

import pytest

from app.attempts.scoring import score_item
from app.attempts.scoring.text import levenshtein, normalize
from app.content.schema import (
    CategoryItem,
    GapSelectItem,
    MatchItem,
    OpenTextItem,
    OrderItem,
    ShortAnswerItem,
    SingleChoiceItem,
    TextSelectItem,
)

SC = SingleChoiceItem.model_validate(
    {
        "id": "i1",
        "type": "single_choice",
        "options": [{"id": "a", "text": "A"}, {"id": "b", "text": "B"}, {"id": "c", "text": "C"}],
        "answer": "b",
    }
)
GAP = GapSelectItem.model_validate(
    {
        "id": "i1",
        "type": "gap_select",
        "text": "{{g1}} und {{g2}}",
        "gaps": [
            {"id": "g1", "options": [{"id": "a", "text": "x"}, {"id": "b", "text": "y"}]},
            {"id": "g2", "options": [{"id": "a", "text": "x"}, {"id": "b", "text": "y"}]},
        ],
        "answer": {"g1": "a", "g2": "b"},
    }
)
ORDER = OrderItem.model_validate(
    {
        "id": "i1",
        "type": "order",
        "parts": [{"id": p, "text": p} for p in "abcde"],
        "answer": list("abcde"),
    }
)
MATCH = MatchItem.model_validate(
    {
        "id": "i1",
        "type": "match",
        "targets": [
            {"id": "t1", "text": "1"},
            {"id": "t2", "text": "2"},
            {"id": "t3", "text": "3"},
        ],
        "options": [{"id": f"o{i}", "text": str(i)} for i in range(1, 5)],
        "answer": {"t1": "o1", "t2": "o2", "t3": "o3"},
    }
)
CAT = CategoryItem.model_validate(
    {
        "id": "i1",
        "type": "category",
        "categories": [{"id": "ja", "text": "ja"}, {"id": "nein", "text": "nein"}],
        "statements": [{"id": "s1", "text": "1"}, {"id": "s2", "text": "2"}],
        "answer": {"s1": "ja", "s2": "nein"},
    }
)
TS = TextSelectItem.model_validate(
    {
        "id": "i1",
        "type": "text_select",
        "segments": [{"id": f"z{i}", "text": str(i)} for i in range(1, 6)],
        "answer": ["z2", "z4"],
    }
)
SA = ShortAnswerItem.model_validate(
    {
        "id": "i1",
        "type": "short_answer",
        "accepted": ["in München", "München"],
        "keywords_all": ["München"],
        "max_words": 4,
    }
)
SA_ANY = ShortAnswerItem.model_validate(
    {
        "id": "i2",
        "type": "short_answer",
        "accepted": ["mit Karte"],
        "keywords_any": ["Karte", "Kartenzahlung"],
        "max_words": 5,
    }
)


def test_normalize_umlauts_and_punctuation():
    assert normalize("  München! ") == normalize("muenchen") == "muenchen"
    assert normalize("Straße, groß.") == "strasse gross"
    assert normalize("17. Juni") == "17 juni"


def test_levenshtein():
    assert levenshtein("kitten", "sitting") == 3
    assert levenshtein("", "abc") == 3
    assert levenshtein("abc", "abc") == 0


def test_single_choice():
    assert score_item(SC, "b").points == 1
    assert score_item(SC, "a").points == 0
    assert score_item(SC, None).points == 0


def test_gap_select_partial():
    s = score_item(GAP, {"g1": "a", "g2": "a"})
    assert (s.points, s.max_points, s.is_correct) == (1, 2, False)
    assert score_item(GAP, {"g1": "a", "g2": "b"}).is_correct


def test_category():
    assert score_item(CAT, {"s1": "ja", "s2": "ja"}).points == 1


def test_order_points_per_part():
    assert score_item(ORDER, list("abcde")).points == 5  # 5 parça = 5 puan
    assert score_item(ORDER, list("abcde")).max_points == 5
    # a, b doğru yerde; d-e doğru ikili; c yanlış → 4
    assert score_item(ORDER, ["a", "b", "d", "e", "c"]).points == 4
    # kullanıcı örneği: a, b doğru; c-d yer değiştirmiş; e doğru yerde → 3
    assert score_item(ORDER, ["a", "b", "d", "c", "e"]).points == 3
    # hepsi bir kaymış: e başta, a-b-c-d zinciri doğru → 4
    assert score_item(ORDER, ["e", "a", "b", "c", "d"]).points == 4
    assert score_item(ORDER, list("edcba")).points == 1  # yalnızca c ortada doğru yerde


def test_order_invalid_permutation_scores_zero():
    assert score_item(ORDER, ["a", "b", "a", "b", "a"]).points == 0  # tekrar
    assert score_item(ORDER, ["a", "b", "c", "d"]).points == 0  # eksik
    assert score_item(ORDER, ["a", "b", "c", "d", "x"]).points == 0  # bilinmeyen


def test_match_reused_option_scores_zero():
    assert score_item(MATCH, {"t1": "o1", "t2": "o2", "t3": "o3"}).points == 3
    # o1 iki hedefe verilmiş: t1 doğru olsa da puan almaz
    assert score_item(MATCH, {"t1": "o1", "t2": "o1", "t3": "o3"}).points == 1


def test_text_select_extra_penalty():
    assert score_item(TS, ["z2", "z4"]).points == 2
    assert score_item(TS, ["z2", "z1"]).points == 0  # 1 doğru − 1 fazla
    assert score_item(TS, ["z2", "z4", "z1"]).points == 1
    assert score_item(TS, ["z1", "z3", "z5"]).points == 0  # en az 0


@pytest.mark.parametrize(
    "answer",
    [
        "München",
        "muenchen",
        "in München.",
        "IN MÜNCHEN",
        "Muenchen",
        "Münchn",
        "in der Stadt München",
    ],
)
def test_short_answer_accepted(answer):
    assert score_item(SA, answer).points == 1


@pytest.mark.parametrize("answer", ["Berlin", "", "   ", "Münch"])
def test_short_answer_wrong(answer):
    assert score_item(SA, answer).points == 0


def test_short_answer_keywords_any():
    assert score_item(SA_ANY, "nur mit EC Karte").points == 1
    assert score_item(SA_ANY, "Kartenzahlung").points == 1
    assert score_item(SA_ANY, "bar").points == 0


def test_short_answer_too_long_is_flagged():
    long = "ich glaube man isst wohl in München"  # 7 kelime > max 4
    s = score_item(SA, long)
    assert s.points == 1 and s.needs_review


def test_short_answer_far_too_long_is_zero_and_flagged():
    s = score_item(SA, "München " * 10)
    assert s.points == 0 and s.needs_review


def test_short_answer_tolerance_only_for_long_words():
    item = ShortAnswerItem.model_validate(
        {"id": "i1", "type": "short_answer", "accepted": ["Bus"], "keywords_all": ["Bus"]}
    )
    assert score_item(item, "Bus").points == 1
    assert score_item(item, "Bis").points == 0  # 3 harf: tolerans yok


@pytest.mark.parametrize(
    "item",
    [SC, GAP, ORDER, MATCH, CAT, TS, SA],
    ids=lambda i: i.type,
)
@pytest.mark.parametrize(
    "bad", [None, 42, "x", [1, 2], {"a": 1}, {"g1": ["a"]}, [None], {1: "a"}, True]
)
def test_malformed_responses_never_crash(item, bad):
    s = score_item(item, bad)
    assert s.points == 0 or item.type == "short_answer"
    assert 0 <= s.points <= s.max_points


def test_open_text_not_auto_scored():
    item = OpenTextItem.model_validate({"id": "i1", "type": "open_text"})
    s = score_item(item, "Ein Text")
    assert (s.points, s.max_points, s.is_correct) == (0, 0, False)


# --------------------------------------------------------------------------- HOE-1 (P03-T04)


def _hoe1_items():
    from pathlib import Path

    import yaml

    from app.content.schema import Task

    path = Path(__file__).resolve().parents[2] / "content" / "_examples" / "ex-hoe1.yaml"
    task = Task.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    return {i.id: i for i in task.items}


@pytest.mark.parametrize(
    ("item_id", "response", "points"),
    [
        ("i1", "mindestens 2 Monate", 1),
        ("i1", "zwei monate", 1),
        ("i2", "450 €", 1),
        ("i3", "6 Wochen vor Beginn", 1),
        ("i4", "Prüfungsausschuss", 1),
        ("i4", "Pruefungsausschuss", 1),  # umlaut yazımı
        ("i4", "Prufungsausschuss", 1),  # bir harf hata (6+ harf)
        ("i4", "Professor", 0),
        ("i5", "dienstags", 1),
        ("i5", "Mittwoch", 0),
    ],
)
def test_hoe1_short_answers_are_tolerant(item_id, response, points):
    assert score_item(_hoe1_items()[item_id], response).points == points
