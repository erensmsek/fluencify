"""Akıcılık metrikleri (P05-T04): sabit zaman damgalı kelime listeleriyle."""

import uuid

import pytest

from app.ai.speech_metrics import (
    Word,
    compute_metrics,
    filler_flags,
    fluency_band,
    load_config,
    normalize,
)


def words(spec: list[tuple[str, float, float]], prob: float | None = None) -> list[Word]:
    return [Word(t, s, e, prob) for t, s, e in spec]


def evenly(n: int, start: float = 0.0, step: float = 0.4, dur: float = 0.3) -> list[Word]:
    """n kelime, her `step` saniyede bir, aralarında 0,1 sn boşluk (duraklama yok)."""
    return [Word(f"wort{i}", start + i * step, start + i * step + dur) for i in range(n)]


def test_normalize():
    assert normalize("Äh,") == "äh"
    assert normalize("„Also…“") == "also"
    assert normalize("...") == ""


def test_empty_transcript():
    m = compute_metrics([], answer_seconds=60)
    assert m.word_count == 0 and m.words_per_minute == 0
    assert m.fluency_band == "niedrig"


def test_words_per_minute_and_ratio():
    # 150 kelime, 0,0 → 59,9 sn (149 × 0,4 + 0,3): ~150 kelime/dk, sürenin tamamı
    m = compute_metrics(evenly(150), answer_seconds=60)
    assert m.speaking_seconds == pytest.approx(59.9)
    assert m.words_per_minute == pytest.approx(150.3, abs=0.1)
    assert m.pause_count == 0 and m.long_pause_count == 0
    assert m.speaking_time_ratio == pytest.approx(0.998, abs=0.001)
    assert m.fluency_band == "hoch"


def test_pauses_short_and_long_thresholds():
    w = words(
        [
            ("Ich", 0.0, 0.3),
            ("finde", 0.4, 0.8),  # 0,1 → yok
            ("das", 1.4, 1.6),  # 0,6 → kısa
            ("gut", 3.2, 3.5),  # 1,6 → uzun (kısa sayısına da dahil)
            ("weil", 4.0, 4.3),  # tam 0,5 → yok (> eşik gerekir)
        ]
    )
    m = compute_metrics(w, answer_seconds=10)
    assert m.pause_count == 2
    assert m.long_pause_count == 1


def test_hesitation_fillers_and_variants():
    w = words(
        [
            ("Ähm,", 0.0, 0.4),
            ("ich", 0.5, 0.7),
            ("äähm", 0.8, 1.2),
            ("glaube", 1.3, 1.7),
            ("Hmm.", 1.8, 2.0),
            ("das", 2.1, 2.3),
            ("öh", 2.4, 2.6),
        ]
    )
    m = compute_metrics(w, answer_seconds=10)
    assert m.filler_count == 4
    assert m.fillers == ["ähm", "äähm", "hmm", "öh"]
    assert m.word_count == 3  # dolgular kelime/dk'ya girmez


def test_contextual_also_counts_only_with_pause_or_filler():
    cfg = load_config()
    # "Also, ich denke" (başta, hemen devam) → dolgu değil
    a = words([("Also,", 0.0, 0.3), ("ich", 0.35, 0.5), ("denke", 0.55, 0.9)])
    assert filler_flags(a, cfg) == [False, False, False]
    # "… gut. Also … das" (önce ve sonra duraklama) → dolgu
    b = words([("gut.", 0.0, 0.3), ("Also", 0.8, 1.1), ("das", 1.6, 1.8)])
    assert filler_flags(b, cfg) == [False, True, False]
    # "also äh" (dolguya bitişik) → ikisi de dolgu
    c = words([("und", 0.0, 0.2), ("also", 0.25, 0.5), ("äh", 0.55, 0.8), ("ja", 0.85, 1.0)])
    assert filler_flags(c, cfg) == [False, True, True, False]
    # cümle içinde akıcı "also" → dolgu değil
    d = words([("das", 0.0, 0.2), ("ist", 0.25, 0.4), ("also", 0.45, 0.7), ("teuer", 0.75, 1.1)])
    assert filler_flags(d, cfg) == [False, False, False, False]


def test_mean_confidence_only_when_given():
    assert compute_metrics(evenly(10), 10).mean_word_confidence is None
    w = [Word("a", 0, 0.2, 0.9), Word("b", 0.3, 0.5, 0.7), Word("c", 0.6, 0.8, None)]
    assert compute_metrics(w, 10).mean_word_confidence == pytest.approx(0.8)


def test_unsorted_input_and_blank_tokens_are_handled():
    w = [Word("b", 1.0, 1.3), Word("…", 0.5, 0.6), Word("a", 0.0, 0.3)]
    m = compute_metrics(w, 10)
    assert m.word_count == 2
    assert m.pause_count == 1  # 0,3 → 1,0 = 0,7 sn


def test_band_points_and_cap():
    assert fluency_band(
        words_per_minute=120,
        long_pauses_per_minute=0.5,
        fillers_per_minute=2,
        speaking_time_ratio=0.9,
    ) == ("hoch", 8)
    assert fluency_band(
        words_per_minute=80, long_pauses_per_minute=2, fillers_per_minute=6, speaking_time_ratio=0.5
    ) == ("mittel", 4)
    assert fluency_band(
        words_per_minute=60,
        long_pauses_per_minute=5,
        fillers_per_minute=12,
        speaking_time_ratio=0.5,
    ) == ("niedrig", 1)
    # Hızlı ama çok kısa: puan yüksek olsa da en fazla "niedrig"
    band, points = fluency_band(
        words_per_minute=140,
        long_pauses_per_minute=0,
        fillers_per_minute=0,
        speaking_time_ratio=0.2,
    )
    assert band == "niedrig" and points == 6


def test_hesitant_learner_is_mittel_or_lower():
    """B1 tarzı: ~80 kelime/dk, dakikada 4 uzun duraklama, sık 'äh', sürenin yarısı."""
    spec: list[tuple[str, float, float]] = []
    t = 0.0
    for i in range(40):
        if i % 6 == 5:
            spec.append(("äh", t, t + 0.3))
            t += 0.4
        if i % 10 == 9:
            t += 2.0  # uzun duraklama
        spec.append((f"w{i}", t, t + 0.35))
        t += 0.6
    m = compute_metrics(words(spec), answer_seconds=90)
    assert 0.3 < m.speaking_time_ratio < 0.5
    assert m.long_pause_count == 4
    assert m.filler_count == 6
    assert m.fluency_band in {"mittel", "niedrig"}
    assert m.fluency_band != "hoch"


def test_metrics_row_is_stored(db, user_client):
    from app.models import Attempt, SpeechMetricsRow, Submission, TaskRow, User

    user = db.query(User).one()
    task = db.query(TaskRow).filter_by(id="ex-speech").one()
    attempt = Attempt(user_id=user.id, task_id=task.id, mode="practice")
    db.add(attempt)
    db.flush()
    sub = Submission(attempt_id=attempt.id, kind="speaking", transcript="Ich finde das gut.")
    db.add(sub)
    db.flush()
    m = compute_metrics(evenly(20), answer_seconds=60)
    db.add(SpeechMetricsRow.from_metrics(sub.id, m))
    db.commit()

    row = db.get(Submission, sub.id).speech_metrics
    assert row is not None and isinstance(row.id, uuid.UUID)
    assert row.word_count == 20
    assert row.fluency_band == m.fluency_band
    assert row.details["fluency_points"] == m.fluency_points


def test_trim_hallucinations_drops_closing_phrase_after_silence():
    from app.ai.speech_metrics import trim_hallucinations

    base = words(
        [("Ich", 0.0, 0.3), ("nehme", 0.4, 0.7), ("das", 0.8, 1.0), ("Wohnheim.", 1.1, 1.6)]
    )
    tail = words([("Vielen", 9.0, 9.3), ("Dank.", 9.3, 9.6)])
    assert trim_hallucinations(base + tail) == base
    # ohne lange Stille bleibt es (echtes „Vielen Dank“ am Ende)
    close = words([("Vielen", 2.0, 2.3), ("Dank.", 2.3, 2.6)])
    assert trim_hallucinations(base + close) == base + close
    # anderer Inhalt nach Stille bleibt
    other = words([("Also", 9.0, 9.3), ("WG.", 9.4, 9.6)])
    assert trim_hallucinations(base + other) == base + other
    # Wörter nach Ende der Aufnahme sind ungültig
    assert trim_hallucinations(base + other, duration=5.0) == base
