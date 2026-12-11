"""P02-T01/T02: içerik şeması, görev tipi kuralları ve doğrulama aracı."""

import copy
import re
import textwrap
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from app.content.loader import load_content
from app.content.schema import Task
from app.content.task_type_rules import check_task_rules, count_words
from app.content.validate import main as validate_main
from tests.conftest import CONTENT_ROOT

EXAMPLES = Path(CONTENT_ROOT) / "_examples"
ITEM_TYPES = {
    "single_choice",
    "gap_select",
    "order",
    "match",
    "category",
    "text_select",
    "short_answer",
    "open_text",
    "speech",
}


def example(name: str) -> dict:
    return yaml.safe_load((EXAMPLES / f"{name}.yaml").read_text(encoding="utf-8"))


def les3_task(n_items: int = 7, n_options: int = 4) -> dict:
    """LES-3 kurallarına uyan (veya uymayan) bir görev sözlüğü üretir."""
    body = " ".join(["Wort"] * 640)
    return {
        "id": "les3-test",
        "task_type": "LES-3",
        "exam_format": "digital",
        "skill": "lesen",
        "level": "C1",
        "topics": ["forschung"],
        "title": "Test",
        "instructions": "Lesen Sie.",
        "timing": {"work_seconds": 900},
        "stimulus": [{"id": "s1", "kind": "text", "body": body}],
        "items": [
            {
                "id": f"i{n}",
                "type": "single_choice",
                "prompt": "Frage?",
                "options": [{"id": c, "text": c.upper()} for c in "abcdef"[:n_options]],
                "answer": "a",
            }
            for n in range(1, n_items + 1)
        ],
        "meta": {"origin": "ai_draft", "created_at": "2026-12-08"},
    }


# --------------------------------------------------------------------------- örnekler


def test_examples_cover_every_item_type():
    bundle = load_content(Path(CONTENT_ROOT))
    examples = [t for tid, t in bundle.tasks.items() if tid in bundle.examples]
    covered = {i.type for t in examples for i in t.items}
    assert covered == ITEM_TYPES


def test_repository_content_is_valid():
    bundle = load_content(Path(CONTENT_ROOT))
    assert bundle.errors == [], "\n".join(map(str, bundle.errors))


def test_valid_les3_passes_rules():
    task = Task.model_validate(les3_task())
    assert check_task_rules(task) == ([], [])
    assert task.max_score() == 7


# --------------------------------------------------------------------------- şema hataları


def test_missing_answer_is_rejected():
    data = example("ex-single-choice")
    del data["items"][0]["answer"]
    with pytest.raises(ValidationError, match="answer"):
        Task.model_validate(data)


def test_answer_must_exist_in_options():
    data = example("ex-single-choice")
    data["items"][0]["answer"] = "z"
    with pytest.raises(ValidationError, match="'z' mevcut değil"):
        Task.model_validate(data)


def test_unknown_field_is_rejected():
    data = example("ex-single-choice")
    data["titel"] = "Tippfehler"
    with pytest.raises(ValidationError, match="titel"):
        Task.model_validate(data)


def test_unknown_topic_is_rejected():
    data = example("ex-single-choice")
    data["topics"] = ["fussball"]
    with pytest.raises(ValidationError, match="bilinmeyen konu"):
        Task.model_validate(data)


def test_gap_marker_missing_in_text():
    data = example("ex-gap-select")
    data["items"][0]["text"] = data["items"][0]["text"].replace("{{g2}}", "___")
    with pytest.raises(ValidationError, match=r"\{\{g2\}\}"):
        Task.model_validate(data)


def test_order_answer_must_be_permutation():
    data = example("ex-order")
    data["items"][0]["answer"] = ["anrede", "anrede", "problem", "versuch", "bitte"]
    with pytest.raises(ValidationError, match="tam bir kez"):
        Task.model_validate(data)


def test_match_option_used_twice():
    data = example("ex-match")
    data["items"][0]["answer"]["t2"] = "o2"
    with pytest.raises(ValidationError, match="yalnızca bir kez"):
        Task.model_validate(data)


def test_text_select_answer_must_be_selectable():
    data = example("ex-text-select")
    data["items"][0]["segments"][1]["selectable"] = False
    with pytest.raises(ValidationError, match="seçilebilir"):
        Task.model_validate(data)


def test_short_answer_needs_accepted_or_keywords():
    data = example("ex-short-answer")
    data["items"][0]["accepted"] = []
    data["items"][0]["keywords_all"] = []
    with pytest.raises(ValidationError, match="accepted"):
        Task.model_validate(data)


def test_audio_stimulus_needs_transcript():
    data = example("ex-single-choice")
    data["stimulus"] = [{"id": "s1", "kind": "audio", "src": "audio/x.mp3"}]
    with pytest.raises(ValidationError, match="transcript"):
        Task.model_validate(data)


def test_adapted_open_needs_source():
    data = example("ex-single-choice")
    data["meta"]["origin"] = "adapted_open"
    with pytest.raises(ValidationError, match="source_refs"):
        Task.model_validate(data)


# --------------------------------------------------------------------------- görev tipi kuralları


def test_les3_wrong_item_count():
    errors, _ = check_task_rules(Task.model_validate(les3_task(n_items=6)))
    assert any("7 puanlanan birim" in e for e in errors)


def test_les3_wrong_option_count():
    errors, _ = check_task_rules(Task.model_validate(les3_task(n_options=3)))
    assert any("4 seçenek" in e for e in errors)


def test_wrong_item_type_for_task_type():
    data = les3_task()
    data["task_type"] = "LES-2"
    errors, _ = check_task_rules(Task.model_validate(data))
    assert any("item tiplerini kabul etmez" in e for e in errors)


def test_wrong_exam_format():
    data = les3_task()
    data["exam_format"] = "papier"
    errors, _ = check_task_rules(Task.model_validate(data))
    assert any("exam_format" in e for e in errors)


def test_unknown_task_type():
    data = les3_task()
    data["task_type"] = "LES-99"
    errors, _ = check_task_rules(Task.model_validate(data))
    assert errors == ["bilinmeyen task_type 'LES-99' (bkz. 02 §4, §4b, §6)"]


def test_text_length_is_only_a_warning():
    data = les3_task()
    data["stimulus"][0]["body"] = "kurz " * 100
    errors, warnings = check_task_rules(Task.model_validate(data))
    assert errors == []
    assert any("100 kelime" in w for w in warnings)


def test_count_words_ignores_gap_markers():
    assert count_words("Ich gehe {{g1}} nach Hause, weil es spät ist.") == 8


@pytest.mark.parametrize("name", [f"ex-les{n}" for n in range(1, 8)])
def test_lesen_examples_follow_task_type_rules(name):
    """P03-T01: LES-1…4 örnekleri düzenleri test etmek için; kurallara uyarı vermeden uyar."""
    errors, warnings = check_task_rules(Task.model_validate(example(name)))
    assert (errors, warnings) == ([], [])


def test_order_parts_count_as_material():
    """LES-2: metin uzunluğu sabit metin başı + sıralanan parçalardan sayılır."""
    data = example("ex-les2")
    data["items"][0]["parts"] = [
        {"id": p["id"], "text": "Wort " * 3} for p in data["items"][0]["parts"]
    ]
    _, warnings = check_task_rules(Task.model_validate(data))
    assert any("LES-2: metin" in w for w in warnings)


def test_les4_targets_appear_in_text():
    """LES-4 düzeni işaretli bölümleri hedef metniyle bulur: metinde aynen geçmeli."""
    data = example("ex-les4")
    body = data["stimulus"][0]["body"]
    assert all(t["text"] in body for t in data["items"][0]["targets"])


@pytest.mark.parametrize("name", ["ex-hoe1", "ex-hoe4", "ex-hoe6", "ex-hoe7"])
def test_hoeren_examples_follow_task_type_rules(name):
    """P03-T04: HOE-1/4/6/7 örnekleri kurallara uyarı vermeden uyar."""
    errors, warnings = check_task_rules(Task.model_validate(example(name)))
    assert (errors, warnings) == ([], [])


_QUOTE = re.compile(r"[„\"“]([^“”\"]+)[“”\"]")


@pytest.mark.parametrize("name", ["ex-audio", "ex-hoe1", "ex-hoe4", "ex-hoe6", "ex-hoe7"])
def test_hoeren_explanation_quotes_appear_in_transcript(name):
    """Gönderimden sonra transkriptte çözüm yerleri `explanation` alıntılarıyla işaretlenir
    (web/src/lib/hoeren-layout.ts): alıntılar transkriptte aynen geçmeli ("…" = kısaltma)."""
    data = example(name)
    transcript = " ".join(s.get("transcript") or "" for s in data["stimulus"])
    for item in data["items"]:
        quotes = _QUOTE.findall(item.get("explanation") or "")
        assert quotes, f"{item['id']}: alıntı yok"
        for q in quotes:
            for part in re.split(r"…|\.\.\.", q):
                part = part.strip().rstrip(".,;:!?")
                if len(part) >= 3:
                    assert part in transcript, f"{item['id']}: {part!r}"


def test_hoe7_written_text_differs_from_audio_in_answer_words_only():
    """HOE-7: yazılı metin kayıtla kelime kelime aynı, yalnızca işaretlenecek 4 kelime farklı."""
    data = example("ex-hoe7")
    item = data["items"][0]
    spoken = data["stimulus"][0]["transcript"].split(":", 1)[1].split()
    assert len(item["segments"]) == len(spoken)
    differing = [s["id"] for s, w in zip(item["segments"], spoken, strict=True) if s["text"] != w]
    assert differing == item["answer"] and len(differing) == 4


# --------------------------------------------------------------------------- doğrulama aracı


def _write(root: Path, rel: str, content: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content), encoding="utf-8")


def test_validator_reports_file_and_line(tmp_path, capsys):
    data = example("ex-single-choice")
    data["items"][1]["answer"] = "x"
    _write(
        tmp_path, "testdaf/lesen/ex-single-choice.yaml", yaml.safe_dump(data, allow_unicode=True)
    )
    assert validate_main([str(tmp_path)]) == 1
    out = capsys.readouterr().out
    assert "testdaf/lesen/ex-single-choice.yaml:" in out
    assert "HATA" in out and "items[1]: answer" in out


def test_validator_id_must_match_filename(tmp_path):
    data = example("ex-single-choice")
    _write(tmp_path, "falscher-name.yaml", yaml.safe_dump(data, allow_unicode=True))
    bundle = load_content(tmp_path)
    assert any("dosya adıyla" in i.message for i in bundle.errors)


def test_validator_missing_media(tmp_path):
    data = example("ex-single-choice")
    data["stimulus"].append(
        {"id": "s2", "kind": "audio", "src": "audio/fehlt.mp3", "transcript": "Hallo"}
    )
    _write(tmp_path, "ex-single-choice.yaml", yaml.safe_dump(data, allow_unicode=True))
    bundle = load_content(tmp_path)
    assert any("medya dosyası yok" in i.message for i in bundle.errors)


def test_validator_duplicate_id(tmp_path):
    data = example("ex-single-choice")
    dump = yaml.safe_dump(data, allow_unicode=True)
    _write(tmp_path, "a/ex-single-choice.yaml", dump)
    _write(tmp_path, "b/ex-single-choice.yaml", dump)
    bundle = load_content(tmp_path)
    assert any("zaten kullanılıyor" in i.message for i in bundle.errors)


def test_validator_warning_does_not_fail(tmp_path):
    data = les3_task()
    data["stimulus"][0]["body"] = "kurz " * 100
    _write(tmp_path, "les3-test.yaml", yaml.safe_dump(data, allow_unicode=True))
    assert validate_main([str(tmp_path)]) == 0


def test_validator_broken_yaml(tmp_path):
    _write(tmp_path, "kaputt.yaml", "id: x\n  title: [unclosed\n")
    bundle = load_content(tmp_path)
    assert bundle.errors and "YAML okunamadı" in bundle.errors[0].message


def test_exam_set_unknown_task(tmp_path):
    _write(
        tmp_path,
        "exam_sets/set1.yaml",
        """
        id: set1
        kind: practice_set
        title: Test
        tasks: [gibt-es-nicht]
        """,
    )
    bundle = load_content(tmp_path)
    assert any("bulunamadı: gibt-es-nicht" in i.message for i in bundle.errors)


def test_examples_are_skipped_when_disabled():
    bundle = load_content(Path(CONTENT_ROOT), include_examples=False)
    assert not bundle.examples


def test_example_dict_is_not_mutated_between_tests():
    # Güvenlik: yardımcı fonksiyonlar her seferinde dosyayı yeniden okur.
    a = example("ex-match")
    b = copy.deepcopy(a)
    a["items"][0]["answer"]["t1"] = "o6"
    assert example("ex-match") == b


def test_order_shuffle_hides_answer_for_various_lengths():
    """4+ parçada karışık sıra hiçbir doğru yer veya doğru ikili içermemeli (P02-T04)."""
    from app.content.public import _order_hints, _shuffled_parts
    from app.content.schema import OrderItem

    for n in range(4, 9):
        ids = [f"x{i}" for i in range(n)]
        item = OrderItem.model_validate(
            {
                "id": "i1",
                "type": "order",
                "parts": [{"id": i, "text": i} for i in ids],
                "answer": ids,
            }
        )
        for seed in ("a", "b", "les2-0001"):
            shown = [p.id for p in _shuffled_parts(item, seed)]
            assert sorted(shown) == sorted(ids)
            assert _order_hints(shown, ids) == 0, (n, seed, shown)
            assert shown == [p.id for p in _shuffled_parts(item, seed)]  # sabit
