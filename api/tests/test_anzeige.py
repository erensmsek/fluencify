"""P08-T05 düzeltmesi: öğretmen sonuç ekranında okunur soru/cevap/çözüm."""

from app.classes import anzeige

SC = {
    "id": "i1",
    "type": "single_choice",
    "prompt": "Warum?",
    "options": [{"id": "a", "text": "Weil es regnet."}, {"id": "b", "text": "Weil es spät ist."}],
}
GAPS = {
    "id": "i1",
    "type": "gap_select",
    "text": "Ich lerne, {{g1}} ich studieren will. {{g2}} regnet es.",
    "gaps": [
        {"id": "g1", "options": [{"id": "a", "text": "weil"}, {"id": "b", "text": "denn"}]},
        {"id": "g2", "options": [{"id": "a", "text": "Heute"}, {"id": "b", "text": "Gestern"}]},
    ],
}
ORDER = {
    "id": "i1",
    "type": "order",
    "prompt": "Ordnen Sie.",
    "parts": [{"id": "x", "text": "Erstens"}, {"id": "y", "text": "Zweitens"}],
}
MATCH = {
    "id": "i1",
    "type": "match",
    "targets": [{"id": "t1", "text": "Abschnitt eins"}],
    "options": [{"id": "einraeumen", "text": "etwas einräumen"}],
}


def test_question_text_replaces_gaps():
    assert anzeige.frage(SC) == "Warum?"
    assert anzeige.frage(GAPS) == "Ich lerne, ___ ich studieren will. ___ regnet es."
    assert anzeige.frage({"id": "i9"}) == "i9"


def test_values_become_texts():
    assert anzeige.wert(SC, "b") == "Weil es spät ist."
    assert anzeige.wert(GAPS, {"g1": "a", "g2": "b"}) == "(1) weil · (2) Gestern"
    assert anzeige.wert(GAPS, {"g1": "a"}) == "(1) weil"
    assert anzeige.wert(ORDER, ["y", "x"]) == "1. Zweitens · 2. Erstens"
    assert anzeige.wert(MATCH, {"t1": "einraeumen"}) == "Abschnitt eins → etwas einräumen"
    assert anzeige.wert({"type": "short_answer"}, "zwei Monate") == "zwei Monate"
    assert (
        anzeige.wert(
            {"type": "text_select", "segments": [{"id": "w1", "text": "Mittwoch"}]}, ["w1"]
        )
        == "Mittwoch"
    )


def test_empty_values_are_none():
    for empty in (None, "", [], {}):
        assert anzeige.wert(SC, empty) is None


def test_long_text_is_shortened():
    long = {"type": "short_answer"}
    out = anzeige.wert(long, "x" * 500)
    assert len(out) <= 120 and out.endswith("…")
