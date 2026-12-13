"""P12-T02: canlı quiz oturumu (WebSocket) — akış, puan, yeniden katılım, yetki, süre.

TestClient her WebSocket'i ayrı bir olay döngüsünde çalıştırır; canlı oturumda tahta ve telefonlar
aynı döngüde buluşmalı. Bu yüzden testler gerçek bir uvicorn sunucusuna (arka plan iş parçacığı)
gerçek WebSocket istemcileriyle bağlanır.
"""

import json
import socket
import threading
import time

import pytest
import uvicorn
from fastapi.testclient import TestClient
from sqlalchemy import select
from websockets.exceptions import ConnectionClosed
from websockets.sync.client import connect

from app.classes import create_teacher as ct
from app.core.config import get_settings
from app.main import app
from app.quiz import live
from app.quiz.models import QuizRun
from tests.conftest import login_as

PW = "geheim-123"
KEYS = ["ex-single-choice:i1", "ex-single-choice:i2"]  # cevaplar: b, a


@pytest.fixture(scope="module")
def server():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    srv = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning", ws="websockets")
    )
    thread = threading.Thread(target=srv.run, daemon=True)
    thread.start()
    for _ in range(100):
        if srv.started:
            break
        time.sleep(0.05)
    yield f"ws://127.0.0.1:{port}"
    srv.should_exit = True
    thread.join(timeout=5)


@pytest.fixture(autouse=True)
def _clean_registry():
    yield
    for pin in list(live.registry.sessions):
        live.registry.remove(pin)


@pytest.fixture
def teacher(db, seeded):
    ct.ensure_teacher(db, "weber@example.de", "Frau Weber", PW)
    c = TestClient(app)
    c.post("/api/auth/login", json={"email": "weber@example.de", "password": PW})
    return c


def _cookie(client: TestClient) -> dict:
    name = get_settings().cookie_name
    return {"Cookie": f"{name}={client.cookies.get(name)}"}


class WS:
    """Küçük senkron istemci: JSON gönder/al."""

    def __init__(self, url, headers=None):
        self.conn = connect(url, additional_headers=headers or {}, open_timeout=5)

    def send_json(self, data):
        self.conn.send(json.dumps(data))

    def receive_json(self, timeout=5):
        return json.loads(self.conn.recv(timeout=timeout))

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def host_ws(server, pin, client):
    return WS(f"{server}/api/quiz/live/{pin}/host", _cookie(client))


def play_ws(server, pin):
    return WS(f"{server}/api/quiz/live/{pin}/play")


def _live(teacher, keys=KEYS, seconds=20):
    quiz = teacher.post(
        "/api/lehrkraft/quiz",
        json={"title": "Live-Test", "question_seconds": seconds, "question_keys": keys},
    ).json()
    res = teacher.post(f"/api/lehrkraft/quiz/{quiz['id']}/live")
    assert res.status_code == 201, res.text
    return quiz, res.json()["pin"]


def until(ws, pred, limit=30):
    for _ in range(limit):
        msg = ws.receive_json()
        if pred(msg):
            return msg
    raise AssertionError("beklenen mesaj gelmedi")


def state(name):
    return lambda m: m.get("type") == "state" and m.get("state") == name


def join(ws, nickname, token=None):
    ws.send_json({"type": "join", "nickname": nickname, "token": token})
    return until(ws, lambda m: m["type"] in ("joined", "error"))


def test_pin_info(teacher):
    _, pin = _live(teacher)
    assert len(pin) == 6 and pin.isdigit()
    info = TestClient(app).get(f"/api/quiz/live/{pin}").json()
    assert info == {"pin": pin, "title": "Live-Test", "state": "lobby", "players": 0}
    res = TestClient(app).get("/api/quiz/live/000000")
    assert res.status_code == 404 and res.json()["error"]["code"] == "QUIZ_PIN_INVALID"


def test_full_game(db, teacher, server):
    quiz, pin = _live(teacher)
    with (
        host_ws(server, pin, teacher) as host,
        play_ws(server, pin) as p1,
        play_ws(server, pin) as p2,
    ):
        assert host.receive_json()["state"] == "lobby"
        assert join(p1, "Lena")["type"] == "joined"
        assert join(p2, "Max")["type"] == "joined"
        lobby = until(host, lambda m: len(m.get("players", [])) == 2)
        assert {p["nickname"] for p in lobby["players"]} == {"Lena", "Max"}

        host.send_json({"type": "start"})
        q = until(p1, state("question"))
        assert q["question"]["index"] == 0 and "answer" not in q["question"]  # cevap sızmaz
        until(p2, state("question"))

        p1.send_json({"type": "answer", "option_id": "b"})  # doğru
        p2.send_json({"type": "answer", "option_id": "c"})  # yanlış → herkes cevapladı → reveal
        r1 = until(p1, state("reveal"))
        r2 = until(p2, state("reveal"))
        assert r1["correct"] is True and 500 <= r1["points"] <= 1000 and r1["rank"] == 1
        assert r2["correct"] is False and r2["points"] == 0 and r2["rank"] == 2
        hr = until(host, state("reveal"))
        assert (
            hr["question"]["answer"] == "b"
            and hr["distribution"]["b"] == 1
            and hr["distribution"]["c"] == 1
        )

        host.send_json({"type": "next"})
        lb = until(host, state("leaderboard"))
        assert [x["nickname"] for x in lb["leaderboard"]] == ["Lena", "Max"]

        host.send_json({"type": "next"})  # 2. soru
        until(p1, state("question"))
        p1.send_json({"type": "answer", "option_id": "b"})  # yanlış (doğru: a)
        p2.send_json({"type": "answer", "option_id": "a"})  # doğru
        until(host, state("reveal"))
        host.send_json({"type": "next"})
        until(host, state("leaderboard"))
        host.send_json({"type": "next"})
        podium = until(host, state("podium"))
        assert len(podium["podium"]) == 2
        assert until(p1, state("podium"))["podium"]

    db.expire_all()
    run = db.scalars(select(QuizRun)).one()
    assert str(run.quiz_id) == quiz["id"]
    assert [x["nickname"] for x in run.leaderboard] == [x["nickname"] for x in podium["podium"]]
    assert [s["correct"] for s in run.question_stats] == [1, 1]
    assert run.question_stats[0]["answered"] == 2
    # Önizlemede "Letzte Runden"
    detail = teacher.get(f"/api/lehrkraft/quiz/{quiz['id']}").json()
    assert detail["last_run_at"] is not None and len(detail["runs"]) == 1
    assert detail["runs"][0]["leaderboard"][0]["rank"] == 1
    assert detail["runs"][0]["question_stats"][1]["players"] == 2


def test_score_hidden_until_reveal(teacher, server):
    """Soru açıkken puan/sıra değişmez; doğru mu yanlış mı çözümde belli olur."""
    _, pin = _live(teacher)
    with (
        host_ws(server, pin, teacher) as host,
        play_ws(server, pin) as p1,
        play_ws(server, pin) as p2,
    ):
        host.receive_json()
        join(p1, "Lena")
        join(p2, "Deniz")
        host.send_json({"type": "start"})
        until(p1, state("question"))
        p1.send_json({"type": "answer", "option_id": "b"})  # doğru, Deniz henüz cevaplamadı
        mine = until(p1, lambda m: m["type"] == "state" and m["answered"])
        assert mine["state"] == "question" and mine["score"] == 0 and mine["correct"] is None
        host.send_json({"type": "next"})  # çözüm
        after = until(p1, state("reveal"))
        assert after["score"] > 0 and after["correct"] is True and after["rank"] == 1


def test_nickname_taken_and_rejoin_keeps_score(teacher, server):
    _, pin = _live(teacher)
    with host_ws(server, pin, teacher) as host:
        host.receive_json()
        with play_ws(server, pin) as p1:
            token = join(p1, "Lena")["token"]
            with play_ws(server, pin) as p2:
                err = join(p2, "lena")
                assert err["type"] == "error" and err["code"] == "NICK_TAKEN"
                assert join(p2, "Max")["type"] == "joined"
                host.send_json({"type": "start"})
                until(p1, state("question"))
                p1.send_json({"type": "answer", "option_id": "b"})
                p1.send_json({"type": "answer", "option_id": "b"})
                err = until(p1, lambda m: m["type"] == "error")
                assert err["code"] == "ALREADY_ANSWERED"
        # p1 bağlantısı koptu → aynı token ile geri döner, puanı korunur
        with play_ws(server, pin) as again:
            back = join(again, "egal", token=token)
            assert back["type"] == "joined" and back["nickname"] == "Lena"
            st = until(again, lambda m: m["type"] == "state")
            assert st["answered"] is True and st["score"] == 0  # puan çözüme kadar gizli
            host.send_json({"type": "next"})
            assert until(again, state("reveal"))["score"] > 0  # puan korunmuş


@pytest.mark.parametrize("who", ["anon", "student", "other_teacher"])
def test_host_requires_owner(db, teacher, server, who):
    _, pin = _live(teacher)
    client = TestClient(app)
    if who == "student":
        login_as(client, "lena@example.de", "Lena")
    elif who == "other_teacher":
        ct.ensure_teacher(db, "mueller@example.de", "Herr Müller", PW)
        client.post("/api/auth/login", json={"email": "mueller@example.de", "password": PW})
    expected = 4401 if who == "anon" else 4403
    headers = _cookie(client) if who != "anon" else {}
    with (
        pytest.raises(ConnectionClosed) as exc,
        WS(f"{server}/api/quiz/live/{pin}/host", headers) as ws,
    ):
        ws.receive_json()
    assert exc.value.rcvd.code == expected


def test_invalid_pin_closes(teacher, server):
    with pytest.raises(ConnectionClosed) as exc, play_ws(server, "999999") as ws:
        ws.receive_json()
    assert exc.value.rcvd.code == 4404


def test_start_needs_players(teacher, server):
    _, pin = _live(teacher)
    with host_ws(server, pin, teacher) as host:
        host.receive_json()
        host.send_json({"type": "start"})
        assert until(host, lambda m: m["type"] == "error")["code"] == "NO_PLAYERS"


def test_time_up_reveals_automatically(monkeypatch, teacher, server):
    monkeypatch.setattr(live, "TIME_SCALE", 0.05)  # 10 sn → 0,5 sn
    _, pin = _live(teacher, seconds=10)
    with host_ws(server, pin, teacher) as host, play_ws(server, pin) as p1:
        host.receive_json()
        join(p1, "Lena")
        host.send_json({"type": "start"})
        until(p1, state("question"))
        r = until(p1, state("reveal"))  # cevap yok, süre doldu
        assert r["answered"] is False and r["correct"] is None


def test_teacher_can_end_session(teacher, server):
    _, pin = _live(teacher)
    with host_ws(server, pin, teacher) as host, play_ws(server, pin) as p1:
        host.receive_json()
        join(p1, "Lena")
        host.send_json({"type": "end"})
        assert until(p1, lambda m: m["type"] == "ended")["type"] == "ended"
        assert until(host, lambda m: m["type"] == "ended")["type"] == "ended"
        for ws in (p1, host):
            with pytest.raises(ConnectionClosed) as exc:
                ws.receive_json()
            assert exc.value.rcvd.code == 4410
    assert TestClient(app).get(f"/api/quiz/live/{pin}").status_code == 404


def test_load_30_clients_latency_under_300ms(teacher, server):
    """P12-T02 kabulü: 30 sanal istemci, yayın gecikmesi < 300 ms."""
    import asyncio

    from websockets.asyncio.client import connect as aconnect

    _, pin = _live(teacher)
    n = 30

    async def run() -> dict:
        players = await asyncio.gather(
            *(aconnect(f"{server}/api/quiz/live/{pin}/play") for _ in range(n))
        )
        for i, ws in enumerate(players):
            await ws.send(json.dumps({"type": "join", "nickname": f"Spieler {i + 1}"}))

        async def until_a(ws, pred):
            while True:
                msg = json.loads(await asyncio.wait_for(ws.recv(), 10))
                if pred(msg):
                    return msg

        await asyncio.gather(*(until_a(ws, lambda m: m["type"] == "joined") for ws in players))
        host = await aconnect(
            f"{server}/api/quiz/live/{pin}/host", additional_headers=_cookie(teacher)
        )
        await until_a(host, lambda m: len(m.get("players", [])) == n)

        async def latency(ws, sent_at, pred):
            await until_a(ws, pred)
            return (time.perf_counter() - sent_at) * 1000

        # (1) Öğretmen "start" → her telefonda soru
        t0 = time.perf_counter()
        await host.send(json.dumps({"type": "start"}))
        start_lat = await asyncio.gather(*(latency(ws, t0, state("question")) for ws in players))

        # (2) Herkes cevaplar → son cevaptan sonra herkeste reveal
        for i, ws in enumerate(players):
            await ws.send(json.dumps({"type": "answer", "option_id": "b" if i % 2 else "a"}))
        t1 = time.perf_counter()
        reveal_lat = await asyncio.gather(*(latency(ws, t1, state("reveal")) for ws in players))
        await asyncio.gather(*(ws.close() for ws in [*players, host]))
        return {"start": sorted(start_lat), "reveal": sorted(reveal_lat)}

    lat = asyncio.run(run())
    p95 = {k: v[int(len(v) * 0.95) - 1] for k, v in lat.items()}
    print(f"\n30 istemci gecikme (ms) p95: start={p95['start']:.0f} reveal={p95['reveal']:.0f}")
    assert p95["start"] < 300 and p95["reveal"] < 300


# --- Oturum yönetimi (Eren bulguları: "Zur Tafel", "Sitzung beenden", öğrenci girişi) -------


def _klasse(teacher, name="Kurs A") -> dict:
    res = teacher.post("/api/lehrkraft/klassen", json={"name": name})
    assert res.status_code == 201, res.text
    return res.json()


def _live_for(teacher, class_id=None):
    quiz = teacher.post(
        "/api/lehrkraft/quiz",
        json={"title": "Klassen-Quiz", "question_seconds": 20, "question_keys": KEYS},
    ).json()
    body = {"class_id": class_id} if class_id else None
    res = teacher.post(f"/api/lehrkraft/quiz/{quiz['id']}/live", json=body)
    return quiz, res


def test_teacher_lists_only_own_sessions(db, teacher):
    k = _klasse(teacher)
    quiz, res = _live_for(teacher, k["id"])
    assert res.status_code == 201
    live_ = res.json()
    assert live_["quiz_id"] == quiz["id"] and live_["class_name"] == "Kurs A"

    mine = teacher.get("/api/lehrkraft/quiz-live").json()
    assert [s["pin"] for s in mine] == [live_["pin"]]
    assert mine[0]["quiz_id"] == quiz["id"] and mine[0]["class_id"] == k["id"]

    ct.ensure_teacher(db, "mueller@example.de", "Herr Müller", PW)
    other = TestClient(app)
    other.post("/api/auth/login", json={"email": "mueller@example.de", "password": PW})
    assert other.get("/api/lehrkraft/quiz-live").json() == []
    assert other.delete(f"/api/lehrkraft/quiz-live/{live_['pin']}").status_code == 403
    # Başka öğretmenin sınıfıyla başlatılamaz
    _, bad = _live_for(other, k["id"])
    assert bad.status_code == 403

    student = TestClient(app)
    login_as(student, "lena@example.de", "Lena")
    assert student.get("/api/lehrkraft/quiz-live").status_code == 403
    assert TestClient(app).get("/api/lehrkraft/quiz-live").status_code == 401


def test_end_session_from_panel_closes_everyone(teacher, server):
    import httpx

    _, res = _live_for(teacher)
    pin = res.json()["pin"]
    base = server.replace("ws://", "http://")
    with host_ws(server, pin, teacher) as host, play_ws(server, pin) as p1:
        assert host.receive_json()["quiz_id"]  # tahta, quiz sayfasına dönüş için quiz_id alır
        join(p1, "Lena")
        r = httpx.delete(f"{base}/api/lehrkraft/quiz-live/{pin}", headers=_cookie(teacher))
        assert r.status_code == 204, r.text
        for ws in (p1, host):
            assert until(ws, lambda m: m["type"] == "ended")["type"] == "ended"
            with pytest.raises(ConnectionClosed) as exc:
                ws.receive_json()
            assert exc.value.rcvd.code == 4410
    assert teacher.get("/api/lehrkraft/quiz-live").json() == []
    assert teacher.delete(f"/api/lehrkraft/quiz-live/{pin}").status_code == 404


def test_student_sees_only_open_sessions_of_own_classes(teacher):
    k1, k2 = _klasse(teacher, "Kurs A"), _klasse(teacher, "Kurs B")
    _, r1 = _live_for(teacher, k1["id"])
    _, r2 = _live_for(teacher, k2["id"])
    _, r3 = _live_for(teacher)  # sınıfsız: yalnızca PIN ile
    pin1 = r1.json()["pin"]

    student = TestClient(app)
    login_as(student, "lena@example.de", "Lena")
    assert student.get("/api/klassen/live-quiz").json() == []  # henüz sınıfta değil
    assert student.post("/api/klassen/beitreten", json={"code": k1["join_code"]}).status_code in (
        200,
        201,
    )
    seen = student.get("/api/klassen/live-quiz").json()
    assert [s["pin"] for s in seen] == [pin1]
    assert seen[0] == {
        "pin": pin1,
        "title": "Klassen-Quiz",
        "state": "lobby",
        "class_name": "Kurs A",
    }
    assert r2.json()["pin"] not in str(seen) and r3.json()["pin"] not in str(seen)
    assert TestClient(app).get("/api/klassen/live-quiz").status_code == 401

    # Biten (podyum) oturum öğrenciye artık gösterilmez
    live.registry.get(pin1).state = live.PODIUM
    assert student.get("/api/klassen/live-quiz").json() == []
