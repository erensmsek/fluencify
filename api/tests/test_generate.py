"""İçerik üretim aracı (P03-T07): brief, istem, birleştirme, kontroller, YAML yazımı."""

from __future__ import annotations

import copy
import datetime as dt
from dataclasses import dataclass
from pathlib import Path

import pytest
import yaml

from app.content import generate as gen
from app.content.loader import load_content
from app.content.schema import Task
from tests.conftest import CONTENT_ROOT

TODAY = dt.date(2026, 12, 13)
REPO_PROMPTS = gen.ROOT / "tools" / "prompts"


@dataclass
class FakeResult:
    data: dict
    provider: str = "fake"
    model: str = "fake-model"


GAP_TEXT = (
    "Viele Studierende lernen allein. Lerngruppen sind aber oft sehr {{g1}}. Wer anderen etwas "
    "erklärt, muss es selbst {{g2}} haben. Wichtig ist, dass sich alle auf feste Termine "
    "{{g3}}. Gruppen ohne Plan verlieren {{g4}} oft in anderen Themen. Wer unsicher ist, kann "
    "das Modell zuerst {{g5}}."
)
LES1_DRAFT = {
    "title": "Lernen in Gruppen",
    "instructions": "Lesen Sie den Text. Wählen Sie für jede Lücke das passende Wort.",
    "items": [
        {
            "id": "i1",
            "type": "gap_select",
            "text": GAP_TEXT,
            "gaps": [
                {
                    "id": f"g{n}",
                    "options": [{"id": x, "text": f"{w}{x}"} for x in "abcd"],
                }
                for n, w in enumerate(["wirksam", "verstanden", "einigen", "sich", "testen"], 1)
            ],
            "answer": {"g1": "a", "g2": "b", "g3": "c", "g4": "d", "g5": "a"},
            "explanation": "1: wirksam …",
        }
    ],
}


@pytest.fixture
def prompts(tmp_path: Path) -> Path:
    (tmp_path / "_base.md").write_text("Basis $level ($woerter Wörter)\n", encoding="utf-8")
    (tmp_path / "LES-1.md").write_text("LES-1: $thema / $hinweise / $aufgabe\n", encoding="utf-8")
    return tmp_path


def brief(**kw) -> gen.Brief:
    data = {
        "id": "les1-9001",
        "task_type": "LES-1",
        "level": "B2",
        "topics": ["hochschule_alltag"],
        "thema": "Lernen in Gruppen",
    } | kw
    return gen.Brief.model_validate(data)


def fake_llm(*drafts: dict):
    calls: list[list[dict]] = []
    queue = list(drafts)

    def llm(messages, schema, kind):
        calls.append(messages)
        return FakeResult(copy.deepcopy(queue.pop(0) if len(queue) > 1 else queue[0]))

    return llm, calls


def solver_answers(answers: dict):
    def solver(messages, schema, kind):
        assert kind == gen.SOLVE_KIND
        assert '"answer"' not in messages[1]["content"]  # anahtar çözücüye gitmez
        return FakeResult({"answers": answers})

    return solver


# --------------------------------------------------------------------------- brief ve istem


def test_load_briefs_list_and_single(tmp_path: Path):
    f = tmp_path / "b.yaml"
    f.write_text(
        yaml.safe_dump({"briefs": [brief().model_dump(mode="json")]}, allow_unicode=True),
        encoding="utf-8",
    )
    assert [b.id for b in gen.load_briefs(f)] == ["les1-9001"]
    f.write_text(yaml.safe_dump(brief(id="x1").model_dump(mode="json")), encoding="utf-8")
    assert gen.load_briefs(f)[0].id == "x1"


@pytest.mark.parametrize(
    "bad, msg", [({"task_type": "LES-99"}, "task_type"), ({"topics": ["mond"]}, "konu")]
)
def test_load_briefs_rejects_unknown(tmp_path: Path, bad, msg):
    f = tmp_path / "b.yaml"
    f.write_text(yaml.safe_dump(brief().model_dump(mode="json") | bad), encoding="utf-8")
    with pytest.raises(ValueError, match=msg):
        gen.load_briefs(f)


def test_build_messages_fills_template_and_example(prompts: Path):
    msgs = gen.build_messages(brief(level="B1"), prompts, Path(CONTENT_ROOT))
    assert msgs[0]["content"].startswith("Basis B1 (112–150 Wörter)")  # B1: %75 uzunluk
    assert "LES-1: Lernen in Gruppen / keine / Lückentext ergänzen" in msgs[1]["content"]
    assert '"gap_select"' in msgs[1]["content"]  # _examples'tan biçim örneği
    assert '"meta"' not in msgs[1]["content"]


def test_build_messages_missing_template(prompts: Path):
    with pytest.raises(FileNotFoundError):
        gen.build_messages(brief(task_type="LES-3"), prompts)


@pytest.mark.skipif(not REPO_PROMPTS.is_dir(), reason="tools/ klasörü bu ortamda yok")
@pytest.mark.parametrize("code", [f"LES-{n}" for n in range(1, 8)])
def test_repo_prompts_exist_for_lesen(code: str):
    msgs = gen.build_messages(brief(task_type=code), REPO_PROMPTS)
    assert "$" not in msgs[0]["content"] + msgs[1]["content"]  # bütün yer tutucular dolu


# --------------------------------------------------------------------------- üretim


def test_generate_clean_task_is_auto_checked(prompts: Path):
    llm, _ = fake_llm(LES1_DRAFT)
    data, report = gen.generate_one(
        brief(),
        llm=llm,
        solver=solver_answers({"i1": LES1_DRAFT["items"][0]["answer"]}),
        lt_checker=lambda text: [],
        content_dir=Path(CONTENT_ROOT),
        prompts_dir=prompts,
        today=TODAY,
        repairs=0,
    )
    assert report.clean and report.solve_points == (5, 5)
    assert data["meta"]["review_status"] == "auto_checked"
    assert data["meta"]["authors"] == ["KI-Entwurf (fake/fake-model)"]
    assert data["timing"] == {"work_seconds": 240}
    assert data["strategy_id"] == "LES-1" and data["exam_format"] == "digital"
    Task.model_validate(data)


def test_solver_mismatch_keeps_draft(prompts: Path):
    llm, _ = fake_llm(LES1_DRAFT)
    wrong = LES1_DRAFT["items"][0]["answer"] | {"g3": "a"}
    data, report = gen.generate_one(
        brief(),
        llm=llm,
        solver=solver_answers({"i1": wrong}),
        lt_checker=None,
        content_dir=Path(CONTENT_ROOT),
        prompts_dir=prompts,
        today=TODAY,
        repairs=0,
    )
    assert data["meta"]["review_status"] == "draft"
    assert report.solve_points == (4, 5)
    assert any("Lösungstest i1: 4/5" in f for f in report.flags)


def test_solver_inner_dict_is_accepted(prompts: Path):
    """Tek item'lı görevde model `answers`'a doğrudan boşluk sözlüğünü yazabiliyor."""
    llm, _ = fake_llm(LES1_DRAFT)
    _, report = gen.generate_one(
        brief(),
        llm=llm,
        solver=solver_answers(LES1_DRAFT["items"][0]["answer"]),
        lt_checker=None,
        content_dir=Path(CONTENT_ROOT),
        prompts_dir=prompts,
        today=TODAY,
        repairs=0,
    )
    assert report.solve_points == (5, 5)


def test_invalid_draft_is_repaired(prompts: Path):
    broken = copy.deepcopy(LES1_DRAFT)
    broken["items"][0]["gaps"][0]["options"] = broken["items"][0]["gaps"][0]["options"][:3]
    llm, calls = fake_llm(broken, LES1_DRAFT)
    data, report = gen.generate_one(
        brief(),
        llm=llm,
        solver=None,
        lt_checker=None,
        content_dir=Path(CONTENT_ROOT),
        prompts_dir=prompts,
        today=TODAY,
        repairs=1,
    )
    assert not report.errors
    assert len(calls) == 2
    assert "4 seçenek olmalı" in calls[1][-1]["content"]  # hata listesi modele geri gider


def test_unrepaired_draft_reports_errors(prompts: Path):
    broken = copy.deepcopy(LES1_DRAFT)
    broken["items"][0]["answer"] = {"g1": "a"}
    llm, calls = fake_llm(broken)
    data, report = gen.generate_one(
        brief(),
        llm=llm,
        solver=None,
        lt_checker=None,
        content_dir=Path(CONTENT_ROOT),
        prompts_dir=prompts,
        today=TODAY,
        repairs=1,
    )
    assert report.errors and len(calls) == 2
    assert data["meta"]["review_status"] == "draft"


def test_length_out_of_range_triggers_one_repair(prompts: Path):
    llm, calls = fake_llm(LES1_DRAFT)
    _, report = gen.generate_one(
        brief(),
        llm=llm,
        solver=None,
        lt_checker=None,
        content_dir=Path(CONTENT_ROOT),
        prompts_dir=prompts,
        today=TODAY,
        repairs=1,
    )
    assert len(calls) == 2
    assert "Ziel sind 150–200 Wörter" in calls[1][-1]["content"]
    assert any("kelime" in w for w in report.warnings)  # son turda uyarı olarak kalır
    assert not report.errors


# --------------------------------------------------------------------------- kontroller


def _example(name: str) -> dict:
    return yaml.safe_load((Path(CONTENT_ROOT) / "_examples" / f"{name}.yaml").read_text("utf-8"))


def test_languagetool_sees_filled_gaps():
    seen: list[str] = []

    @dataclass
    class Issue:
        start: int
        end: int
        original: str
        suggestion: str | None
        rule_id: str

    def checker(text: str):
        seen.append(text)
        i = text.find("wirksam")
        return [Issue(i, i + 7, "wirksam", "wirksamer", "X")] if i >= 0 else []

    task = Task.model_validate(_example("ex-les1"))
    flags = gen.languagetool_flags(task, checker)
    assert any("erstaunlich wirksam sein" in t for t in seen)  # boşluk doğru cevapla dolu
    assert not any("{{" in t for t in seen)
    assert len(flags) == 1 and "items.i1.text" in flags[0] and "→ wirksamer" in flags[0]


def test_languagetool_ignores_sentence_start_in_fragments():
    @dataclass
    class Issue:
        start: int
        end: int
        original: str
        suggestion: str | None
        rule_id: str

    def checker(text: str):
        return [Issue(0, 3, text[:3], text[:3].upper(), "UPPERCASE_SENTENCE_START")]

    task = Task.model_validate(_example("ex-les4"))
    flags = gen.languagetool_flags(task, checker)
    # Seçenekler („einen Lösungsvorschlag machen“) atlanır, nokta ile biten metinler atlanmaz.
    assert not any("einraeumen" in f or "vorschlag:" in f for f in flags)
    assert any("stimulus.s1" in f for f in flags)


def test_les4_targets_must_be_quotes():
    data = _example("ex-les4")
    data["items"][0]["targets"][0]["text"] = "Dieser Satz steht nicht im Text"
    task, report = gen.check_task_data(data, lt_checker=None, solver=None)
    assert any("wörtlich" in e for e in report.errors)


def test_les7_needs_chart():
    data = _example("ex-les7")
    data["stimulus"] = data["stimulus"][:1]
    _, report = gen.check_task_data(data, lt_checker=None, solver=None)
    assert any("Grafik" in e for e in report.errors)


@pytest.mark.parametrize("name", [f"ex-les{n}" for n in range(1, 8)])
def test_examples_pass_structural_checks(name: str):
    _, report = gen.check_task_data(_example(name), lt_checker=None, solver=None)
    assert not report.errors


def test_solver_exception_is_flagged():
    def boom(*a):
        raise RuntimeError("weg")

    _, report = gen.check_task_data(_example("ex-les3"), lt_checker=None, solver=boom)
    assert report.flags == ["Lösungstest nicht möglich: RuntimeError"]


# --------------------------------------------------------------------------- YAML


def test_dump_task_roundtrip_and_loader(tmp_path: Path):
    data = _example("ex-les1") | {"id": "les1-9001"}
    data["meta"] = data["meta"] | {"created_at": TODAY}
    text = gen.dump_task(data | {"_chart": {"x": 1}})
    assert "_chart" not in text
    assert "answer: {g1: a, g2: b, g3: b, g4: c, g5: a}" in text
    assert "- {id: a, text: wirksam}" in text
    assert "text: |" in text  # çok satırlı metin blok olarak
    assert yaml.safe_load(text) == {k: v for k, v in data.items()}

    path = gen.task_path(tmp_path, "LES-1", "les1-9001")
    assert path.relative_to(tmp_path).as_posix() == "testdaf/lesen/LES-1/les1-9001.yaml"
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")
    bundle = load_content(tmp_path, include_examples=False)
    assert "les1-9001" in bundle.tasks and not bundle.errors


def test_task_path_generic_goes_to_uebungen(tmp_path: Path):
    p = gen.task_path(tmp_path, "GEN-MC", "x")
    assert p.relative_to(tmp_path).parts[0] == "uebungen"


def test_chart_source_is_valid_yaml():
    chart = {
        "type": "bar",
        "title": "T",
        "x": "Kat",
        "series": ["2020"],
        "unit": "%",
        "rows": [{"Kat": "A", "2020": 1}],
    }
    spec = yaml.safe_load(gen.chart_source("les7-9001", "content/x.yaml", chart, "s2"))
    assert spec["data"] == [{"Kat": "A", "2020": 1}]
    assert spec["stimulus"] == "s2" and "y_label" not in spec
