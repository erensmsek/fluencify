"""P04-T02: kalibrasyon seti ve rapor hesapları."""

from pathlib import Path

import pytest

from app.ai.calibration import CalibrationItem, ModelReport, Run, band, load_set, markdown
from app.ai.rubric import count_words
from app.content.loader import load_content
from app.core.config import get_settings

CONTENT = Path(get_settings().content_dir)


def _set():
    return load_set(CONTENT / "calibration")


def test_calibration_set_is_complete_and_points_to_real_tasks():
    items = _set()
    tasks = load_content(CONTENT, include_examples=True).tasks
    assert len(items) >= 12
    assert all(i.task_id in tasks for i in items)
    types = {tasks[i.task_id].task_type for i in items}
    assert types == {"SCH-1", "SCH-2"}
    # her bant temsil ediliyor
    assert {band(i.expected_score) for i in items} == {0, 1, 2}


@pytest.mark.parametrize(
    "item_id, words_ok", [("kal-06", lambda n: n < 120), ("kal-12", lambda n: n > 200)]
)
def test_length_rule_examples_really_violate_the_limit(item_id, words_ok):
    item = next(i for i in _set() if i.id == item_id)
    assert words_ok(count_words(item.text))


def test_calibration_dir_is_not_loaded_as_tasks():
    tasks = load_content(CONTENT, include_examples=True).tasks
    assert not any(t.startswith("kal-") for t in tasks)


def test_band():
    assert [band(s) for s in range(6)] == [0, 0, 1, 1, 2, 2]


def test_report_metrics():
    runs = [
        Run("a", 5, scores=[4, 4, 5], latencies=[2, 2, 2]),  # ±1 ok, aynı bant, tutarlı
        Run(
            "b", 2, scores=[4, 5, 3], latencies=[4, 4, 4]
        ),  # medyan 4: ±1 değil, bant değil, tutarsız
        Run("c", 1, errors=["LLM_UNAVAILABLE"]),
    ]
    rep = ModelReport("m", runs)
    assert rep.attempts == 7
    assert rep.success_rate == pytest.approx(6 / 7)
    assert rep.within_one == 0.5
    assert rep.same_band == 0.5
    assert rep.consistency == 0.5
    assert rep.mean_latency == 3
    assert rep.bias == pytest.approx(((4 - 5) + (4 - 2)) / 2)
    table = markdown([rep])
    assert "| m | 86 % | 50 % | 50 % | 50 % | +0.50 | 3.0 sn |" in table
    assert "| c | 1 | – (1× LLM_UNAVAILABLE) |" in table


def test_item_validation():
    with pytest.raises(ValueError):
        CalibrationItem(id="x", task_id="t", expected_score=6, rationale="r", text="t")
