"""P18-T06: kalibrasyon raporu (isimsiz karşılaştırma tablosu ve kabul kontrolü)."""

import pytest

from app.placement.calibration import (
    CalibrationError,
    Row,
    collect,
    item_report,
    parse_known,
    render,
    summarize,
)
from tests.conftest import login_as
from tests.test_placement import _answer_block


def test_parse_known_csv():
    text = "email,bekannt\n Anna@Example.de , b1\n\n# Kommentar\nben@example.de,C1\n"
    assert parse_known(text) == {"anna@example.de": "B1", "ben@example.de": "C1"}
    with pytest.raises(CalibrationError):
        parse_known("anna@example.de,B3\n")
    with pytest.raises(CalibrationError):
        parse_known("nur-eine-spalte\n")


def test_summary_and_acceptance():
    rows = [Row(i, "B1", "B1", minutes=10.0, answered=10) for i in range(1, 7)]
    rows += [Row(7, "B1", "B2", minutes=12.0), Row(8, "A2", "B2", minutes=14.0)]
    s = summarize(rows)
    assert (s.people, s.exact, s.within_one) == (8, 6, 7)
    assert s.within_one_ratio == 7 / 8 and s.avg_minutes == 10.8
    assert s.passed  # 87,5 % ≥ 80 %, ≤ 15 dk, 8 kişi

    assert not summarize(rows[:7]).passed  # 7 kişi yetmez
    slow = [Row(i, "B1", "B1", minutes=20.0) for i in range(1, 9)]
    assert not summarize(slow).passed
    missing = summarize([*rows, Row(9, "C1", None)])
    assert missing.missing == 1 and missing.people == 8


def test_collect_and_render_are_anonymous(client, db):
    # Kişi 1: hep yanlış → A1; kişi 2: hep doğru → C1; kişi 3: hiç test yapmadı
    login_as(client, email="weak@example.de", name="Weak")
    a = client.post("/api/placement").json()["id"]
    _answer_block(client, a, correct=False)
    _answer_block(client, a, correct=False)
    client.post(f"/api/placement/{a}/finish")
    client.post("/api/auth/logout")

    login_as(client, email="strong@example.de", name="Strong")
    b = client.post("/api/placement").json()["id"]
    for _ in range(4):
        _answer_block(client, b, correct=True)
    client.post(f"/api/placement/{b}/finish")

    known = {"weak@example.de": "A2", "strong@example.de": "C1", "nobody@example.de": "B1"}
    rows, ids = collect(db, known)
    assert [(r.person, r.known, r.result, r.answered) for r in rows] == [
        (1, "A2", "A1", 10),
        (2, "C1", "C1", 20),
        (3, "B1", None, 0),
    ]
    assert all(r.minutes is not None and r.minutes >= 0 for r in rows[:2])

    flagged = item_report(db, ids)  # her madde yalnızca bir kez cevaplandı → aday yok
    assert flagged == []
    text = render(rows, summarize(rows), flagged)
    assert "@" not in text and "weak" not in text and "strong" not in text
    assert "| 1 | A2 | A1 | -1 |" in text and "| 3 | B1 | – (nicht beendet)" in text
    assert "NICHT BESTANDEN" in text  # yalnızca 2 kişi
