"""Schreiben değerlendirme hattı (P04-T05). Gerçek LLM ve LanguageTool çağrılmaz.

Kabul: sert kurallar (kısa metin puan tavanı, konu dışı), alıntının metinde bulunup konuma
çevrilmesi, bulunamayan alıntının atılması, LT ve LLM çakışmasında LT önceliği.
"""

import copy
from pathlib import Path

import pytest
import yaml

from app.ai import languagetool
from app.ai.languagetool import LTIssue
from app.ai.llm_gateway import LLMResult, LLMUnavailableError
from app.ai.rubric import apply_hard_rules, count_words, load_rubric
from app.content.schema import Task
from app.submissions import queue, writing_pipeline
from app.submissions.queue import JobError
from app.submissions.writing_pipeline import (
    Annotation,
    evaluate_writing,
    locate_quote,
    looks_german,
    merge_annotations,
    precheck,
)
from tests.conftest import CONTENT_ROOT

GERMAN = (
    "Heute studieren viele Studierende online. Einerseits spart man dadurch Zeit, weil der Weg "
    "zur Universität entfällt. Andererseits fehlt der direkte Kontakt zu den Kommilitonen, der "
    "für Diskussionen sehr wichtig ist. Meiner Meinung nach ist eine Mischung am besten."
)
CRIT = {
    k: {"score": 3, "comment": "ok"}
    for k in ("inhalt", "aufgabenerfuellung", "kohaerenz", "wortschatz", "grammatik")
}


def _base_task() -> dict:
    path = Path(CONTENT_ROOT) / "_examples" / "ex-open-text.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _task(task_type="GEN-WRITE", rubric_id="GEN-WRITE", **changes) -> Task:
    data = copy.deepcopy(_base_task())
    data["task_type"] = task_type
    data["scoring"]["rubric_id"] = rubric_id
    data.update(changes)
    return Task.model_validate(data)


def _llm_answer(**overrides) -> dict:
    answer = {
        "score": 4,
        "summary": "Gut verständlicher Text.",
        "criteria": copy.deepcopy(CRIT),
        "strengths": ["Klare Argumente"],
        "improvements": ["Mehr Konnektoren"],
        "issues": [],
        "source_errors": [],
        "redemittel": ["Einerseits …, andererseits …"],
        "improved_paragraph": "Heute studieren immer mehr Studierende online.",
    }
    answer.update(overrides)
    return answer


class FakeLLM:
    def __init__(self, answer=None, error=None):
        self.answer = answer or _llm_answer()
        self.error = error
        self.calls = []

    def __call__(self, messages, schema, task_kind):
        self.calls.append((messages, schema, task_kind))
        if self.error:
            raise self.error
        return LLMResult(self.answer, "fake", "fake-model", 12, cached=False)


def _no_lt(_text):
    return []


# --- Rubrikler ve kelime sayısı ---------------------------------------------------------


@pytest.mark.parametrize("rubric_id", ["SCH-1", "SCH-2", "GEN-WRITE"])
def test_rubric_files_load_and_render(rubric_id):
    rubric = load_rubric(rubric_id)
    text = rubric.render()
    assert rubric.id == rubric_id
    assert "`aufgabenerfuellung`" in text
    assert "- 5:" in text and "- 0:" in text


def test_all_rubric_files_are_valid():
    for path in (Path(CONTENT_ROOT) / "rubrics").glob("*.yaml"):
        assert load_rubric(path.stem).id == path.stem


def test_count_words():
    assert count_words("Das ist ein E-Mail-Programm, 2023 gekauft.") == 6
    assert count_words("  ") == 0


# --- Kabul: sert kurallar -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("words", "expected", "rule"),
    [(100, 2, "SCH1_UNDER_120"), (150, 3, "SCH1_UNDER_200"), (250, 5, None)],
)
def test_sch1_length_caps(words, expected, rule):
    score, _, applied = apply_hard_rules("SCH-1", score=5, criteria=CRIT, words=words)
    assert score == expected
    assert applied == ([rule] if rule else [])


@pytest.mark.parametrize(("words", "expected"), [(60, 3), (120, 5), (210, 3)])
def test_sch2_length_caps(words, expected):
    score, _, _ = apply_hard_rules("SCH-2", score=5, criteria=CRIT, words=words)
    assert score == expected


def test_cap_does_not_raise_low_score():
    score, _, applied = apply_hard_rules("SCH-1", score=1, criteria=CRIT, words=50)
    assert (score, applied) == (1, [])


def test_off_topic_caps_total_at_one():
    crit = copy.deepcopy(CRIT)
    crit["inhalt"]["score"] = 1
    score, _, applied = apply_hard_rules("SCH-1", score=4, criteria=crit, words=250)
    assert (score, applied) == (1, ["OFF_TOPIC"])


def test_source_errors_reduce_task_fulfilment():
    score, crit, applied = apply_hard_rules(
        "SCH-2",
        score=4,
        criteria=CRIT,
        words=120,
        source_errors=["Zahl 50 % steht nicht in der Grafik"],
    )
    assert crit["aufgabenerfuellung"]["score"] == 2
    assert CRIT["aufgabenerfuellung"]["score"] == 3  # Eingabe bleibt unverändert
    assert applied == ["SOURCE_ERRORS"]


def test_generic_rubric_uses_task_word_limits():
    assert apply_hard_rules("GEN-WRITE", score=5, criteria=CRIT, words=30, min_words=80)[0] == 2
    assert apply_hard_rules("GEN-WRITE", score=5, criteria=CRIT, words=70, min_words=80)[0] == 3
    assert apply_hard_rules("GEN-WRITE", score=5, criteria=CRIT, words=300, max_words=150)[0] == 3
    assert apply_hard_rules("GEN-WRITE", score=5, criteria=CRIT, words=100, min_words=80)[0] == 5


# --- Ön kontrol ------------------------------------------------------------------------------


def test_precheck_errors():
    with pytest.raises(JobError, match="TEXT_EMPTY"):
        precheck("   ")
    with pytest.raises(JobError, match="TEXT_TOO_SHORT"):
        precheck("Ich bin krank.")
    with pytest.raises(JobError, match="NOT_GERMAN"):
        precheck(
            "Today many students study online because it saves time and money, "
            "but they miss the contact with other people at the university."
        )
    with pytest.raises(JobError, match="NOT_GERMAN"):
        precheck(
            "Bugün birçok öğrenci çevrimiçi okuyor çünkü zaman ve para tasarrufu sağlıyor, "
            "ama üniversitedeki diğer insanlarla teması özlüyorlar."
        )
    assert precheck(GERMAN) == count_words(GERMAN)


def test_looks_german_with_mistakes():
    assert looks_german("ich habe gestern nach berlin gefahren und meine freund war da auch")


# --- Kabul: alıntı → konum ---------------------------------------------------------------


def test_locate_quote_exact_and_tolerant():
    text = "Ich finde online ist gut weil ich mag das."
    assert locate_quote(text, "weil ich mag das") == (25, 41)
    assert locate_quote(text, "„Weil  ich MAG das“") == (25, 41)
    assert locate_quote(text, "das steht nicht im Text") is None
    assert locate_quote(text, "  ") is None


# --- Kabul: LT önceliği -----------------------------------------------------------------------


def test_lt_wins_on_overlap():
    lt = [Annotation(10, 15, "grammatik", "languagetool", "x", "y", "LT")]
    llm = [
        Annotation(12, 20, "wortschatz", "llm", "a", None, "LLM überlappt"),
        Annotation(30, 35, "kohaerenz", "llm", "b", None, "LLM frei"),
        Annotation(0, 10, "aufgabe", "llm", "c", None, "grenzt nur an"),
    ]
    merged = merge_annotations(lt, llm)
    assert [(a.source, a.start) for a in merged] == [("llm", 0), ("languagetool", 10), ("llm", 30)]


# --- Hattın tamamı ----------------------------------------------------------------------------


def test_pipeline_end_to_end_with_fakes():
    text = GERMAN
    lt_issue = LTIssue(
        start=text.index("Kommilitonen"),
        end=text.index("Kommilitonen") + len("Kommilitonen"),
        category="rechtschreibung",
        original="Kommilitonen",
        suggestion="Kommilitoninnen",
        message="Test-LT",
        rule_id="R",
    )
    llm = FakeLLM(
        _llm_answer(
            issues=[
                {
                    "quote": "Meiner Meinung nach ist eine Mischung am besten",
                    "category": "kohaerenz",
                    "explanation": "Begründung fehlt.",
                    "suggestion": "… weil sie Flexibilität und Austausch verbindet.",
                },
                {  # erfundenes Zitat → wird verworfen
                    "quote": "Das Studium ist kostenlos",
                    "category": "aufgabe",
                    "explanation": "x",
                },
                {  # überlappt mit LT → LT gewinnt
                    "quote": "zu den Kommilitonen",
                    "category": "wortschatz",
                    "explanation": "y",
                },
            ]
        )
    )
    task = _task()  # GEN-WRITE, min_words 80
    fb = evaluate_writing(task, text, llm=llm, lt=lambda _t: [lt_issue])

    words = count_words(text)
    assert words < 80 / 2 + 10  # kurzer Text
    meta = fb.criteria["meta"]
    assert meta["rubric_id"] == "GEN-WRITE"
    assert meta["llm_score"] == 4
    assert meta["dropped_quotes"] == 1
    assert meta["languagetool"] == "ok"
    assert fb.score == (2 if words < 40 else 3)  # Längenregel greift
    assert fb.criteria["strengths"] == ["Klare Argumente"]
    assert (fb.provider, fb.model, fb.from_cache) == ("fake", "fake-model", False)

    anns = [(a.source, a.category, a.original) for a in fb.annotations]
    assert anns == [
        ("languagetool", "rechtschreibung", "Kommilitonen"),
        ("llm", "kohaerenz", "Meiner Meinung nach ist eine Mischung am besten"),
    ]
    for a in fb.annotations:
        assert text[a.start : a.end] == a.original

    # İstem: rubrik, LT hatası ve metin LLM'e gidiyor
    messages, _, task_kind = llm.calls[0]
    assert task_kind == "schreiben:GEN-WRITE"
    assert "### GEN-WRITE" in messages[0]["content"]
    assert "„Kommilitonen“" in messages[1]["content"]
    assert text in messages[1]["content"]


def test_sch2_prompt_contains_source_text_and_chart_data():
    task = _task(
        task_type="SCH-2",
        rubric_id="SCH-2",
        stimulus=[
            {"id": "s1", "kind": "text", "title": "Radverkehr", "body": "Immer mehr fahren Rad."},
            {
                "id": "s2",
                "kind": "chart",
                "title": "Anteil Rad",
                "data": {"2015": 18, "2023": 31},
            },
        ],
    )
    llm = FakeLLM()
    evaluate_writing(task, GERMAN, llm=llm, lt=_no_lt)
    user = llm.calls[0][0][1]["content"]
    assert "Immer mehr fahren Rad." in user
    assert '{"2015": 18, "2023": 31}' in user


def test_languagetool_down_still_gives_feedback():
    def lt_down(_t):
        raise languagetool.LanguageToolError("weg")

    fb = evaluate_writing(_task(), GERMAN, llm=FakeLLM(), lt=lt_down)
    assert fb.criteria["meta"]["languagetool"] == "unavailable"
    assert fb.score is not None


def test_llm_unavailable_becomes_job_error():
    llm = FakeLLM(error=LLMUnavailableError("alle weg"))
    with pytest.raises(JobError) as exc_info:
        evaluate_writing(_task(), GERMAN, llm=llm, lt=_no_lt)
    assert exc_info.value.code == "LLM_UNAVAILABLE"


def test_missing_rubric_is_job_error():
    with pytest.raises(JobError) as exc_info:
        evaluate_writing(_task(rubric_id="GIBT-ES-NICHT"), GERMAN, llm=FakeLLM(), lt=_no_lt)
    assert exc_info.value.code == "RUBRIC_MISSING"


# --- Worker üzerinden (veritabanı) ---------------------------------------------------------


def test_worker_runs_pipeline_and_api_returns_feedback(user_client, db, monkeypatch):
    monkeypatch.setattr(writing_pipeline, "_default_llm", FakeLLM())
    monkeypatch.setattr(languagetool, "check_text", _no_lt)

    attempt = user_client.post("/api/attempts", json={"task_id": "ex-open-text"}).json()
    res = user_client.post(
        "/api/submissions/writing", json={"attempt_id": attempt["id"], "text": GERMAN}
    )
    sub_id = res.json()["id"]
    assert queue.process_next_job(db) is True

    body = user_client.get(f"/api/submissions/{sub_id}").json()
    assert body["status"] == "done", body
    assert body["feedback"]["score"] in (2, 3)
    assert body["feedback"]["criteria"]["meta"]["rubric_id"] == "GEN-WRITE"
    assert body["text"] == GERMAN


def test_worker_marks_not_german(user_client, db, monkeypatch):
    monkeypatch.setattr(writing_pipeline, "_default_llm", FakeLLM())
    monkeypatch.setattr(languagetool, "check_text", _no_lt)
    attempt = user_client.post("/api/attempts", json={"task_id": "ex-open-text"}).json()
    text = "This is an English text about studying online and why it is good for students."
    sub_id = user_client.post(
        "/api/submissions/writing", json={"attempt_id": attempt["id"], "text": text}
    ).json()["id"]
    queue.process_next_job(db)
    body = user_client.get(f"/api/submissions/{sub_id}").json()
    assert (body["status"], body["error_code"], body["text"]) == ("failed", "NOT_GERMAN", text)


def test_signature_start_after_closing_formula():
    text = "Ich komme morgen. Mit freundlichen Grüßen, Eren Bağ"
    assert text[writing_pipeline.signature_start(text) :].strip() == "Eren Bağ"
    assert (
        writing_pipeline.signature_start(
            "Ich grüße dich und erzähle dir heute sehr viel über mein langes Studium."
        )
        is None
    )
    assert writing_pipeline.signature_start("Kein Gruß hier") is not None
    assert writing_pipeline.signature_start("Ohne Formel") is None


def test_real_gateway_with_all_providers_down_becomes_job_error():
    """P04-T09: gerçek gateway, bütün sağlayıcılar 503 → LLM_UNAVAILABLE (metin gönderimde kalır)."""
    import httpx

    from app.ai.llm_gateway import LLMGateway, ProviderConfig
    from app.core.config import Settings

    providers = [
        ProviderConfig(name=n, base_url=f"https://{n}.test/v1", api_key="k", model="m")
        for n in ("groq", "openrouter")
    ]
    gw = LLMGateway(
        providers,
        settings=Settings(llm_max_retries=0, demo_mode=False),
        transport=httpx.MockTransport(lambda r: httpx.Response(503)),
        sleep=lambda s: None,
    )
    with pytest.raises(JobError) as exc_info:
        evaluate_writing(_task(), GERMAN, llm=gw.complete_json, lt=_no_lt)
    assert exc_info.value.code == "LLM_UNAVAILABLE"
