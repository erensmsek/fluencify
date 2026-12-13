"""P24 (A4): demo öğretmeni, sınıf, ödevler, sonuçlar ve quiz — sıfırlamadan sonra API üzerinden."""

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.demo import reset, seed
from app.main import app

PW_L = "lernende-test-1"
PW_F = "fortgeschritten-test-1"
PW_T = "lehrkraft-test-1"


def _settings(**over):
    base = {
        "demo_mode": True,
        "demo_lernende_password": PW_L,
        "demo_fortgeschritten_password": PW_F,
        "demo_lehrkraft_password": PW_T,
    }
    return get_settings().model_copy(update={**base, **over})


def _login(email: str, pw: str) -> TestClient:
    c = TestClient(app)
    r = c.post("/api/auth/login", json={"email": email, "password": pw})
    assert r.status_code == 200, r.text
    return c


def _snapshot() -> dict:
    t = _login("demo.lehrkraft@example.de", PW_T)
    klassen = t.get("/api/lehrkraft/klassen").json()
    kid = klassen[0]["id"]
    ha = t.get(f"/api/lehrkraft/klassen/{kid}/hausaufgaben").json()
    ergebnisse = {
        a["title"]: t.get(f"/api/lehrkraft/hausaufgaben/{a['id']}/ergebnisse").json() for a in ha
    }
    quizze = t.get("/api/lehrkraft/quiz").json()
    return {"klassen": klassen, "ha": ha, "ergebnisse": ergebnisse, "quizze": quizze, "client": t}


def test_modules_are_discovered():
    names = [n for n, _ in seed.seed_functions()]
    assert "classes" in names and "quiz" in names
    assert names == sorted(names)


def test_teacher_demo_is_complete_and_deterministic():
    summary = reset.run(settings=_settings(), terminate_others=False, log=lambda _: None)
    assert summary["lehrkraft"] == "demo.lehrkraft@example.de"
    assert summary["module"]["classes"]["code"] == "B2KURS"
    assert summary["module_seconds"] < 10  # P24-T03

    snap = _snapshot()
    t = snap["client"]
    assert t.get("/api/lehrkraft/me").status_code == 200
    (klasse,) = snap["klassen"]
    assert klasse["name"] == "TestDaF-Kurs B2" and klasse["join_code"] == "B2KURS"
    assert klasse["member_count"] == 9

    ha = {a["title"]: a for a in snap["ha"]}
    assert len(ha) == 5
    lesen = snap["ergebnisse"]["Lesen: Lernen in der Gruppe"]
    statuses = [z["status"] for z in lesen["rows"]]
    assert statuses.count("ueberfaellig") == 1 and statuses.count("verspaetet") == 1
    assert lesen["hardest_items"], "en zor sorular dolu olmalı"
    schreiben = snap["ergebnisse"]["Schreiben: Jobben neben dem Studium"]
    ki = [z for z in schreiben["rows"] if z["status"] in ("erledigt", "verspaetet")]
    assert len(ki) == 6 and all(z["ki_score"] for z in ki)
    sprechen = snap["ergebnisse"]["Sprechen: Wohnheim oder WG?"]
    spoken = [z for z in sprechen["rows"] if z["status"] in ("erledigt", "verspaetet")]
    assert len(spoken) == 5 and all(z["ki_score"] for z in spoken)
    assert not [z for z in sprechen["rows"] if z["status"] in ("in_bewertung", "bewertung_fehler")]
    hoeren = ha["Hören: Lernen im Schlaf?"]
    assert hoeren["done_count"] == 5 and hoeren["member_count"] == 9

    # Ayrıntı: bir öğrencinin Lesen cevapları ve bir yazma gönderiminin KI geri bildirimi
    aid = ha["Lesen: Lernen in der Gruppe"]["id"]
    uid = next(z["user_id"] for z in lesen["rows"] if z["status"] == "erledigt")
    detail = t.get(f"/api/lehrkraft/hausaufgaben/{aid}/ergebnisse/{uid}").json()
    assert detail["attempts"] and detail["attempts"][0]["items"]
    sid = ha["Schreiben: Jobben neben dem Studium"]["id"]
    wuid = ki[0]["user_id"]
    wdetail = t.get(f"/api/lehrkraft/hausaufgaben/{sid}/ergebnisse/{wuid}").json()
    assert wdetail["submission"]["text"] and wdetail["submission"]["feedback"]["score"]
    spid = ha["Sprechen: Wohnheim oder WG?"]["id"]
    sdetail = t.get(f"/api/lehrkraft/hausaufgaben/{spid}/ergebnisse/{spoken[0]['user_id']}").json()
    ssub = sdetail["submission"]
    assert ssub["kind"] == "speaking" and ssub["transcript"] and ssub["feedback"]["summary"]
    assert ssub["speech_metrics"]["word_count"] > 30 and ssub["speech_metrics"]["fluency_band"]

    # Quiz: biri oynanmış (Letzte Runden), biri yeni
    quizze = {q["title"]: q for q in snap["quizze"]}
    assert set(quizze) == {"Konnektoren – Wiederholung", "Wortschatz B2"}
    played = t.get(f"/api/lehrkraft/quiz/{quizze['Konnektoren – Wiederholung']['id']}").json()
    assert played["question_count"] == 6 and len(played["runs"]) == 1
    assert len(played["runs"][0]["leaderboard"]) == 9
    assert quizze["Wortschatz B2"]["last_run_at"] is None

    # Deniz (öğrenci) sınıfın ödevlerini görür: Hören açık, Lesen yapılmış
    d = _login("demo.fortgeschritten@example.de", PW_F)
    mine = {a["title"]: a["status"] for a in d.get("/api/hausaufgaben").json()}
    assert mine["Hören: Lernen im Schlaf?"] == "offen"
    assert mine["Lesen: Lernen in der Gruppe"] == "erledigt"
    assert mine["Sprechen: Wohnheim oder WG?"] == "erledigt"
    # Lena sınıfta değil (demoda kodla katılır)
    lena = _login("demo.lernende@example.de", PW_L)
    assert lena.get("/api/klassen").json() == []
    assert lena.post("/api/klassen/beitreten", json={"code": "b2kurs"}).status_code in (200, 201)

    # Aynı komut → aynı veri (sabit tohum)
    first = {
        k: [(z["display_name"], z["status"], z["percent"]) for z in v["rows"]]
        for k, v in snap["ergebnisse"].items()
    }
    reset.run(settings=_settings(), terminate_others=False, log=lambda _: None)
    again = _snapshot()
    second = {
        k: [(z["display_name"], z["status"], z["percent"]) for z in v["rows"]]
        for k, v in again["ergebnisse"].items()
    }
    assert first == second


def test_without_teacher_password_skips_teacher_data():
    logs: list[str] = []
    summary = reset.run(
        settings=_settings(demo_lehrkraft_password=""), terminate_others=False, log=logs.append
    )
    assert summary["lehrkraft"] is None
    assert summary["module"]["classes"] is None and summary["module"]["quiz"] is None
    assert any("DEMO_LEHRKRAFT_PASSWORD" in line for line in logs)
    assert logs[-1].startswith("Fertig in")
