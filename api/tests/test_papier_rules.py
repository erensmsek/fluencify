"""P16-T01: kâğıt tabanlı TestDaF (LV/HV/SA/MA) görev kuralları."""

from app.content.schema import Skill, Task
from app.content.task_type_rules import PAPIER_SECTIONS, RULES, check_task_rules

LV3_OPTIONS = ["Ja", "Nein", "Text sagt dazu nichts"]


def choice_task(task_type: str, skill: str, n_items: int, options: list[str], **timing) -> Task:
    stimulus = (
        {"id": "s1", "kind": "text", "body": "Ein kurzer Text."}
        if skill == "lesen"
        else {"id": "s1", "kind": "audio", "src": "a.mp3", "transcript": "Ein kurzer Text."}
    )
    return Task.model_validate(
        {
            "id": f"{task_type.lower()}-test",
            "task_type": task_type,
            "exam_format": "papier",
            "skill": skill,
            "level": "C1",
            "topics": ["forschung"],
            "title": "Test",
            "instructions": "Lesen Sie.",
            "timing": timing,
            "stimulus": [stimulus],
            "items": [
                {
                    "id": f"i{n}",
                    "type": "single_choice",
                    "prompt": "Aussage?",
                    "options": [{"id": f"o{k}", "text": t} for k, t in enumerate(options)],
                    "answer": "o0",
                }
                for n in range(1, n_items + 1)
            ],
            "meta": {"origin": "ai_draft", "created_at": "2026-12-13"},
        }
    )


def short_answer_task(task_type: str, n_items: int, **timing) -> Task:
    return Task.model_validate(
        {
            "id": f"{task_type.lower()}-test",
            "task_type": task_type,
            "exam_format": "papier",
            "skill": "hoeren",
            "level": "C1",
            "topics": ["forschung"],
            "title": "Test",
            "instructions": "Hören Sie.",
            "timing": timing,
            "stimulus": [
                {"id": "s1", "kind": "audio", "src": "a.mp3", "transcript": "Ein Vortrag."}
            ],
            "items": [
                {
                    "id": f"i{n}",
                    "type": "short_answer",
                    "prompt": "Was?",
                    "accepted": ["Antwort"],
                }
                for n in range(1, n_items + 1)
            ],
            "meta": {"origin": "ai_draft", "created_at": "2026-12-13"},
        }
    )


def test_all_14_paper_task_types_exist():
    papier = {code for code, r in RULES.items() if r.exam_format == "papier"}
    expected = {"LV-1", "LV-2", "LV-3", "HV-1", "HV-2", "HV-3", "SA-1"} | {
        f"MA-{n}" for n in range(1, 8)
    }
    assert papier == expected


def test_lv3_valid_task_passes():
    assert check_task_rules(choice_task("LV-3", "lesen", 10, LV3_OPTIONS)) == ([], [])


def test_lv3_needs_fixed_option_texts():
    errors, _ = check_task_rules(choice_task("LV-3", "lesen", 10, ["Ja", "Nein", "Vielleicht"]))
    assert any("Text sagt dazu nichts" in e for e in errors)


def test_lv3_needs_10_items():
    errors, _ = check_task_rules(choice_task("LV-3", "lesen", 9, LV3_OPTIONS))
    assert any("10 puanlanan birim" in e for e in errors)


def test_lv2_needs_3_options():
    assert check_task_rules(choice_task("LV-2", "lesen", 10, ["A", "B", "C"]))[0] == []
    errors, _ = check_task_rules(choice_task("LV-2", "lesen", 10, ["A", "B", "C", "D"]))
    assert any("3 seçenek" in e for e in errors)


def test_hv2_richtig_falsch():
    assert check_task_rules(choice_task("HV-2", "hoeren", 10, ["Richtig", "Falsch"]))[0] == []
    errors, _ = check_task_rules(choice_task("HV-2", "hoeren", 10, ["Falsch", "Richtig"]))
    assert any("Richtig / Falsch" in e for e in errors)


def test_hv2_played_once():
    errors, _ = check_task_rules(
        choice_task("HV-2", "hoeren", 10, ["Richtig", "Falsch"], listen_count=2)
    )
    assert any("listen_count 1" in e for e in errors)


def test_hv3_must_be_played_twice():
    assert check_task_rules(short_answer_task("HV-3", 7, listen_count=2))[0] == []
    errors, _ = check_task_rules(short_answer_task("HV-3", 7))
    assert any("listen_count 2" in e for e in errors)


def test_hv1_eight_short_answers():
    assert check_task_rules(short_answer_task("HV-1", 8))[0] == []
    errors, _ = check_task_rules(short_answer_task("HV-1", 7))
    assert any("8 puanlanan birim" in e for e in errors)


def test_paper_task_needs_paper_format():
    task = choice_task("LV-3", "lesen", 10, LV3_OPTIONS).model_copy(
        update={"exam_format": "digital"}
    )
    errors, _ = check_task_rules(task)
    assert any("exam_format" in e for e in errors)


def test_papier_sections_match_official_structure():
    lv, hv = PAPIER_SECTIONS[Skill.LESEN], PAPIER_SECTIONS[Skill.HOEREN]
    assert (lv.section_seconds, lv.transfer_seconds, lv.items) == (3600, 600, 30)
    assert (hv.section_seconds, hv.transfer_seconds, hv.items) == (2400, 600, 25)
    assert PAPIER_SECTIONS[Skill.SCHREIBEN].section_seconds == 3600
    assert PAPIER_SECTIONS[Skill.SPRECHEN].section_seconds == 2100
    # Toplam saf sınav süresi 3 sa 15 dk.
    assert sum(s.section_seconds for s in PAPIER_SECTIONS.values()) == 195 * 60
    # Bölümdeki birim sayısı görev kurallarının toplamıyla tutarlı.
    for sec in (lv, hv):
        assert sum(RULES[c].units for c in sec.task_types) == sec.items
