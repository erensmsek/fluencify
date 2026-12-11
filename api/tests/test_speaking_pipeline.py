"""Sprechen değerlendirme hattı ve rubrikleri (P05-T05).

Kabul (otomatik kısım): sert kurallar ve SPR-1'in puansız akışı. Gerçek kayıtlarla kalibrasyon:
P05 devir notları.
"""

import copy
from pathlib import Path

import pytest
import yaml

from app.ai import languagetool
from app.ai.languagetool import LTIssue
from app.ai.llm_gateway import LLMResult, LLMUnavailableError
from app.ai.speaking_rubric import (
    SPEAKING_CRITERIA,
    apply_speaking_rules,
    load_speaking_rubric,
    rubrics_dir,
)
from app.content.schema import Task
from app.submissions import speaking_pipeline
from app.submissions.models import SpeechMetricsRow
from app.submissions.queue import JobError
from app.submissions.speaking_pipeline import SpeakingFeedbackLLM, evaluate_speaking
from tests.conftest import CONTENT_ROOT

TRANSCRIPT = (
    "Also, ich würde dir das Wohnheim empfehlen. Einerseits ist es billiger und nah an der Uni. "
    "Andererseits ist die WG in der Innenstadt, das ist schön. Aber ich denke, das Geld ist "
    "wichtiger, deshalb Wohnheim."
)


def _task(task_id="ex-spr2", **changes) -> Task:
    data = yaml.safe_load((Path(CONTENT_ROOT) / "_examples" / f"{task_id}.yaml").read_text())
    data = copy.deepcopy(data)
    for k, v in changes.items():
        if k == "rubric_id":
            data["scoring"]["rubric_id"] = v
        else:
            data[k] = v
    return Task.model_validate(data)


def _metrics(ratio=0.8, band="mittel") -> SpeechMetricsRow:
    return SpeechMetricsRow(
        speaking_seconds=72,
        word_count=110,
        words_per_minute=92,
        pause_count=6,
        long_pause_count=1,
        filler_count=3,
        speaking_time_ratio=ratio,
        mean_word_confidence=None,
        fluency_band=band,
        details={},
    )


def _llm_data(score=4, inhalt=4, fluessigkeit=4, **extra) -> dict:
    criteria = {k: {"score": score, "comment": f"{k} ok"} for k in SPEAKING_CRITERIA}
    criteria["inhalt"]["score"] = inhalt
    criteria["fluessigkeit"]["score"] = fluessigkeit
    data = {
        "score": score,
        "summary": "Gute Abwägung.",
        "criteria": criteria,
        "strengths": ["Klare Entscheidung"],
        "improvements": ["Mehr Nachteile der WG nennen"],
        "issues": [
            {
                "quote": "deshalb Wohnheim",
                "category": "grammatik",
                "explanation": "Hier fehlt ein vollständiger Satz.",
                "suggestion": "deshalb würde ich das Wohnheim nehmen",
            },
            {"quote": "steht nicht im Transkript", "category": "wortschatz", "explanation": "x"},
        ],
        "source_errors": [],
        "redemittel": ["Ein Vorteil wäre …"],
        "better_phrasings": [
            {"original": "das ist schön", "improved": "das ist ein großer Vorteil"},
            {"original": "erfunden", "improved": "x"},
        ],
    }
    data.update(extra)
    SpeakingFeedbackLLM.model_validate(data)  # test verisi şemaya uymalı
    return data


class FakeLLM:
    def __init__(self, data):
        self.data = data
        self.calls = []

    def __call__(self, messages, schema, task_kind):
        self.calls.append((messages, schema, task_kind))
        return LLMResult(self.data, "fake", "fake-model", 5)


def _no_lt(_text):
    return []


# --- Rubrikler ---------------------------------------------------------------------------


def test_all_speaking_rubrics_are_valid():
    files = sorted(rubrics_dir().glob("*.yaml"))
    assert {p.stem for p in files} >= {"SPR-1", "SPR-2", "SPR-3", "GEN-SPEAK"}
    for path in files:
        rubric = load_speaking_rubric(path.stem)
        text = rubric.render()
        assert "`fluessigkeit`" in text and "- 5:" in text and "- 0:" in text
    assert load_speaking_rubric("SPR-1").scored is False
    assert "NICHT benotet" in load_speaking_rubric("SPR-1").render()
    assert load_speaking_rubric("SPR-3").source_based is True


def test_speaking_rubrics_do_not_disturb_writing_rubrics():
    # Yazma testi rubrics/*.yaml'ı tarar; konuşma rubrikleri alt klasörde durur.
    assert not list((Path(CONTENT_ROOT) / "rubrics").glob("SPR-*.yaml"))


# --- Sert kurallar -----------------------------------------------------------------------


def _crit(**scores):
    base = {k: {"score": 4, "comment": ""} for k in SPEAKING_CRITERIA}
    for k, v in scores.items():
        base[k]["score"] = v
    return base


@pytest.mark.parametrize(
    ("ratio", "expected", "rule"), [(0.2, 2, "SHORT_ANSWER"), (0.3, 5, None), (0.9, 5, None)]
)
def test_short_answer_cap(ratio, expected, rule):
    score, _, applied = apply_speaking_rules(
        score=5, criteria=_crit(), speaking_time_ratio=ratio, fluency_band="hoch"
    )
    assert score == expected
    assert applied == ([rule] if rule else [])


def test_off_topic_and_source_errors_and_fluency_band():
    score, crit, applied = apply_speaking_rules(
        score=4,
        criteria=_crit(inhalt=1, fluessigkeit=4, aufgabenerfuellung=3),
        speaking_time_ratio=0.8,
        fluency_band="niedrig",
        source_errors=["Erfundene Zahl"],
    )
    assert score == 1
    assert crit["aufgabenerfuellung"]["score"] == 2
    assert crit["fluessigkeit"]["score"] == 2
    assert applied == ["SOURCE_ERRORS", "FLUENCY_BAND", "OFF_TOPIC"]


# --- Hat --------------------------------------------------------------------------------


def test_spr2_feedback_with_annotations_and_phrasings():
    llm = FakeLLM(_llm_data())
    fb = evaluate_speaking(_task(), TRANSCRIPT, _metrics(), llm=llm, lt=_no_lt)
    assert fb.score == 4
    assert fb.criteria["korrektheit"] == {"score": 4, "comment": "korrektheit ok"}
    assert [a.original for a in fb.annotations] == ["deshalb Wohnheim"]
    assert fb.criteria["meta"]["dropped_quotes"] == 1
    assert fb.criteria["better_phrasings"] == [
        {"original": "das ist schön", "improved": "das ist ein großer Vorteil"}
    ]
    assert fb.criteria["meta"]["rubric_id"] == "SPR-2"
    assert fb.provider == "fake"

    messages, schema, kind = llm.calls[0]
    assert kind == "sprechen:SPR-2" and schema is SpeakingFeedbackLLM
    user = messages[1]["content"]
    assert "Wohnheim oder WG" in user and TRANSCRIPT in user
    assert "Wörter pro Minute (ohne Füllwörter): 92" in user
    assert "80% der vorgesehenen Zeit" in user
    assert "Vorgesehene Sprechzeit: 90 Sekunden" in user
    assert "Aussprache kannst du nicht beurteilen" in messages[0]["content"]


def test_short_answer_rule_uses_metrics():
    fb = evaluate_speaking(
        _task(), TRANSCRIPT, _metrics(ratio=0.2), llm=FakeLLM(_llm_data(score=4)), lt=_no_lt
    )
    assert fb.score == 2
    assert fb.criteria["meta"]["applied_rules"] == ["SHORT_ANSWER"]
    assert fb.criteria["meta"]["llm_score"] == 4


def test_spr1_is_not_scored():
    task = _task(task_type="SPR-1", rubric_id="SPR-1")
    fb = evaluate_speaking(task, TRANSCRIPT, _metrics(), llm=FakeLLM(_llm_data()), lt=_no_lt)
    assert fb.score is None
    assert fb.criteria["inhalt"] == {"comment": "inhalt ok"}
    assert all("score" not in fb.criteria[k] for k in SPEAKING_CRITERIA)
    assert fb.criteria["meta"]["scored"] is False
    assert fb.criteria["strengths"] and fb.summary


def test_spr3_includes_source_and_applies_source_errors():
    llm = FakeLLM(_llm_data(source_errors=["Die Uni hat 500 Rechner (Text: 200)."]))
    fb = evaluate_speaking(_task("ex-spr3"), TRANSCRIPT, _metrics(), llm=llm, lt=_no_lt)
    assert fb.criteria["aufgabenerfuellung"]["score"] == 3
    assert fb.criteria["source_errors"] == ["Die Uni hat 500 Rechner (Text: 200)."]
    user = llm.calls[0][0][1]["content"]
    assert "Lesetext (Quelle) – Klausur per Mausklick" in user
    assert "200 Rechnern" in user


def test_source_errors_ignored_without_source():
    llm = FakeLLM(_llm_data(source_errors=["x"]))
    fb = evaluate_speaking(_task(), TRANSCRIPT, _metrics(), llm=llm, lt=_no_lt)
    assert fb.criteria["aufgabenerfuellung"]["score"] == 4
    assert fb.criteria["source_errors"] == []


def test_languagetool_keeps_only_grammar_on_transcript():
    def lt(_text):
        def issue(cat, rule, original):
            start = TRANSCRIPT.index(original)
            return LTIssue(start, start + len(original), cat, original, "y", "msg", rule)

        return [
            issue("grammatik", "DE_AGREEMENT", "das Geld ist"),
            issue("rechtschreibung", "GERMAN_SPELLER_RULE", "Wohnheim"),
            issue("zeichensetzung", "KOMMA_ZWISCHEN", "Also"),
            issue("grammatik", "UPPERCASE_SENTENCE_START", "billiger"),
        ]

    llm = FakeLLM(_llm_data(issues=[]))
    fb = evaluate_speaking(_task(), TRANSCRIPT, _metrics(), llm=llm, lt=lt)
    assert [(a.source, a.original) for a in fb.annotations] == [("languagetool", "das Geld ist")]
    assert "„das Geld ist“" in llm.calls[0][0][1]["content"]


def test_languagetool_down_does_not_block():
    def down(_text):
        raise languagetool.LanguageToolError("down")

    fb = evaluate_speaking(_task(), TRANSCRIPT, _metrics(), llm=FakeLLM(_llm_data()), lt=down)
    assert fb.criteria["meta"]["languagetool"] == "unavailable"
    assert fb.score == 4


def test_errors_map_to_job_codes():
    def unavailable(*_a):
        raise LLMUnavailableError("alle down")

    with pytest.raises(JobError) as e:
        evaluate_speaking(_task(), TRANSCRIPT, _metrics(), llm=unavailable, lt=_no_lt)
    assert e.value.code == "LLM_UNAVAILABLE"
    with pytest.raises(JobError) as e:
        evaluate_speaking(
            _task(rubric_id="SPR-99"), TRANSCRIPT, _metrics(), llm=FakeLLM({}), lt=_no_lt
        )
    assert e.value.code == "RUBRIC_MISSING"


def test_pipeline_is_used_by_worker(monkeypatch):
    calls = []

    def fake(task, sub):
        calls.append(task.id)
        raise JobError("LLM_UNAVAILABLE")

    monkeypatch.setattr(speaking_pipeline, "handle_analysis", fake)
    from app.submissions import speaking

    class Sub:
        speech_metrics = _metrics()

    class DB:
        def refresh(self, *_a, **_k):
            pass

    with pytest.raises(JobError):
        speaking.analyze_speaking(DB(), Sub(), _task())
    assert calls == ["ex-spr2"]


def test_pronunciation_remarks_are_removed():
    data = _llm_data(
        strengths=["Flüssige und klare Aussprache", "Klare Entscheidung"],
        improvements=["Achten Sie auf die Betonung", "Nennen Sie mehr Nachteile"],
    )
    fb = evaluate_speaking(_task(), TRANSCRIPT, _metrics(), llm=FakeLLM(data), lt=_no_lt)
    assert fb.criteria["strengths"] == ["Klare Entscheidung"]
    assert fb.criteria["improvements"] == ["Nennen Sie mehr Nachteile"]
