"""Canlı quiz oturumu (P12-T02): durum makinesi ve bellek içi kayıt.

Durumlar: lobby → question → reveal → leaderboard → question … → podium.
- Öğretmen (host) "start" ile ilk soruyu açar, "next" ile ilerler (question'da "next" süreyi bitirir).
- Soru süresi dolunca ya da bağlı herkes cevaplayınca otomatik olarak reveal'e geçilir.
- Puan: doğru cevap 500 + 500 × (kalan süre / toplam süre), yanlış 0 (en çok 1000).
- Oyuncular takma adla katılır; dönen `token` ile bağlantı koparsa aynı oyuncu olarak geri döner.

Durum tek süreçte, bellekte tutulur (uvicorn tek worker). Ölçek gerekirse Redis pub/sub (P12 planı).
Podyumda sıralama ve soru istatistikleri `quiz_runs` tablosuna yazılır.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import secrets
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime

from fastapi import WebSocket

LOBBY, QUESTION, REVEAL, LEADERBOARD, PODIUM = (
    "lobby",
    "question",
    "reveal",
    "leaderboard",
    "podium",
)
MAX_PLAYERS = 60
NICK_MAX = 20
SESSION_TTL_SECONDS = 3 * 3600
POINTS_BASE = 500
POINTS_SPEED = 500

# Testler süreyi kısaltabilir (saniye çarpanı).
TIME_SCALE = 1.0


@dataclass
class Answer:
    option_id: str
    correct: bool
    points: int
    ms: int


@dataclass
class Player:
    id: str
    nickname: str
    token: str
    score: int = 0
    answers: dict[int, Answer] = field(default_factory=dict)
    sockets: set[WebSocket] = field(default_factory=set)

    @property
    def connected(self) -> bool:
        return bool(self.sockets)

    @property
    def correct_count(self) -> int:
        return sum(1 for a in self.answers.values() if a.correct)


class LiveError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass
class LiveSession:
    pin: str
    quiz_id: uuid.UUID
    teacher_id: uuid.UUID
    title: str
    questions: list[dict]
    seconds: int
    on_finish: Callable[[LiveSession], None] | None = None
    # İsteğe bağlı sınıf: o sınıfın öğrencileri açık oturumu uygulamada görür (/klassen).
    class_id: uuid.UUID | None = None
    class_name: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    state: str = LOBBY
    index: int = -1
    question_started: float = 0.0  # time.monotonic()
    started_at: datetime | None = None
    created: float = field(default_factory=time.monotonic)
    players: dict[str, Player] = field(default_factory=dict)
    hosts: set[WebSocket] = field(default_factory=set)
    finished_saved: bool = False
    _timer: asyncio.Task | None = None
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    # ------------------------------------------------------------------ yardımcılar

    @property
    def question(self) -> dict | None:
        return self.questions[self.index] if 0 <= self.index < len(self.questions) else None

    @property
    def duration(self) -> float:
        return self.seconds * TIME_SCALE

    def remaining_ms(self) -> int:
        if self.state != QUESTION:
            return 0
        left = self.duration - (time.monotonic() - self.question_started)
        return max(0, int(left * 1000))

    def shown_score(self, player: Player) -> int:
        """Soru açıkken o sorunun puanı henüz gösterilmez (doğru/yanlış çözümden önce belli olmasın)."""
        if self.state == QUESTION and (mine := player.answers.get(self.index)) is not None:
            return player.score - mine.points
        return player.score

    def ranking(self) -> list[Player]:
        return sorted(
            self.players.values(), key=lambda p: (-self.shown_score(p), p.nickname.lower())
        )

    def rank_of(self, player: Player) -> int:
        return self.ranking().index(player) + 1

    def answered_count(self) -> int:
        return sum(1 for p in self.players.values() if self.index in p.answers)

    def distribution(self) -> dict[str, int]:
        q = self.question
        counts = {o["id"]: 0 for o in (q["options"] if q else [])}
        for p in self.players.values():
            a = p.answers.get(self.index)
            if a and a.option_id in counts:
                counts[a.option_id] += 1
        return counts

    # ------------------------------------------------------------------ oyuncular

    def join(self, nickname: str, token: str | None = None) -> Player:
        if token:
            for p in self.players.values():
                if p.token == token:
                    return p  # yeniden katılım
        nick = " ".join((nickname or "").split())[:NICK_MAX]
        if not nick:
            raise LiveError("NICK_REQUIRED", "Bitte geben Sie einen Spitznamen ein.")
        if self.state == PODIUM:
            raise LiveError("QUIZ_OVER", "Dieses Quiz ist schon beendet.")
        if any(p.nickname.lower() == nick.lower() for p in self.players.values()):
            raise LiveError("NICK_TAKEN", "Dieser Spitzname ist schon vergeben.")
        if len(self.players) >= MAX_PLAYERS:
            raise LiveError("SESSION_FULL", "Dieses Quiz ist voll.")
        player = Player(id=uuid.uuid4().hex[:12], nickname=nick, token=secrets.token_urlsafe(16))
        self.players[player.id] = player
        return player

    def answer(self, player: Player, option_id: str) -> bool:
        """Cevabı kaydeder. Dönüş: herkes cevapladı mı (erken reveal için)."""
        q = self.question
        if self.state != QUESTION or q is None:
            raise LiveError("NOT_OPEN", "Gerade läuft keine Frage.")
        if self.index in player.answers:
            raise LiveError("ALREADY_ANSWERED", "Sie haben schon geantwortet.")
        if option_id not in {o["id"] for o in q["options"]}:
            raise LiveError("BAD_OPTION", "Unbekannte Antwort.")
        elapsed = time.monotonic() - self.question_started
        remaining = max(0.0, self.duration - elapsed)
        correct = option_id == q["answer"]
        points = round(POINTS_BASE + POINTS_SPEED * remaining / self.duration) if correct else 0
        player.answers[self.index] = Answer(option_id, correct, points, int(elapsed * 1000))
        player.score += points
        connected = [p for p in self.players.values() if p.connected]
        return bool(connected) and all(self.index in p.answers for p in connected)

    # ------------------------------------------------------------------ akış

    def start(self) -> None:
        if self.state != LOBBY:
            raise LiveError("ALREADY_STARTED", "Das Quiz läuft schon.")
        if not self.players:
            raise LiveError("NO_PLAYERS", "Es ist noch niemand beigetreten.")
        self.started_at = datetime.now(UTC)
        self._open_question(0)

    def _open_question(self, index: int) -> None:
        self.index = index
        self.state = QUESTION
        self.question_started = time.monotonic()

    def reveal(self) -> None:
        if self.state == QUESTION:
            self.state = REVEAL

    def next(self) -> None:
        if self.state == LOBBY:
            self.start()
        elif self.state == QUESTION:
            self.reveal()
        elif self.state == REVEAL:
            self.state = LEADERBOARD
        elif self.state == LEADERBOARD:
            if self.index + 1 < len(self.questions):
                self._open_question(self.index + 1)
            else:
                self.state = PODIUM
        if self.state == PODIUM and not self.finished_saved and self.on_finish:
            self.finished_saved = True
            self.on_finish(self)

    # ------------------------------------------------------------------ görünümler

    def _question_view(self, *, with_answer: bool) -> dict | None:
        q = self.question
        if q is None:
            return None
        view = {
            "index": self.index,
            "total": len(self.questions),
            "prompt": q["prompt"],
            "options": q["options"],
            "seconds": self.seconds,
            "remaining_ms": self.remaining_ms(),
        }
        if with_answer:
            view["answer"] = q["answer"]
        return view

    def _board(self, limit: int) -> list[dict]:
        return [
            {"rank": i + 1, "nickname": p.nickname, "score": p.score, "correct": p.correct_count}
            for i, p in enumerate(self.ranking()[:limit])
        ]

    def host_view(self) -> dict:
        reveal = self.state in (REVEAL, LEADERBOARD)
        return {
            "type": "state",
            "role": "host",
            "pin": self.pin,
            "quiz_id": str(self.quiz_id),
            "title": self.title,
            "state": self.state,
            "players": [
                {"nickname": p.nickname, "connected": p.connected} for p in self.players.values()
            ],
            "question": self._question_view(with_answer=reveal) if self.state != LOBBY else None,
            "answered": self.answered_count() if self.state in (QUESTION, REVEAL) else 0,
            "distribution": self.distribution() if reveal else None,
            "leaderboard": self._board(5) if self.state in (LEADERBOARD, PODIUM) else None,
            "podium": self._board(3) if self.state == PODIUM else None,
        }

    def player_view(self, player: Player) -> dict:
        mine = player.answers.get(self.index)
        reveal = self.state in (REVEAL, LEADERBOARD, PODIUM)
        q = self._question_view(with_answer=reveal) if self.state in (QUESTION, REVEAL) else None
        return {
            "type": "state",
            "role": "player",
            "title": self.title,
            "state": self.state,
            "nickname": player.nickname,
            "score": self.shown_score(player),
            "rank": self.rank_of(player),
            "players": len(self.players),
            "question": q,
            "answered": mine is not None,
            "my_option": mine.option_id if mine and self.state != QUESTION else None,
            "correct": mine.correct if mine and reveal else None,
            "points": mine.points if mine and reveal else None,
            "podium": self._board(3) if self.state == PODIUM else None,
        }

    # ------------------------------------------------------------------ yayın

    async def broadcast(self) -> None:
        host_msg = json.dumps(self.host_view())
        for ws in list(self.hosts):
            await _safe_send(ws, host_msg)
        for p in list(self.players.values()):
            msg = json.dumps(self.player_view(p))
            for ws in list(p.sockets):
                await _safe_send(ws, msg)

    def schedule_timer(self) -> None:
        """Soru açıldığında: süre dolunca reveal + yayın."""
        if self._timer and not self._timer.done():
            self._timer.cancel()
        if self.state != QUESTION:
            return
        index = self.index

        async def _run() -> None:
            await asyncio.sleep(self.duration)
            async with self.lock:
                if self.state == QUESTION and self.index == index:
                    self.reveal()
                    await self.broadcast()

        self._timer = asyncio.get_running_loop().create_task(_run())

    def stop(self) -> None:
        if self._timer and not self._timer.done():
            self._timer.cancel()

    def stats(self) -> list[dict]:
        out = []
        for i, q in enumerate(self.questions):
            answers = [p.answers[i] for p in self.players.values() if i in p.answers]
            out.append(
                {
                    "key": q["key"],
                    "prompt": q["prompt"],
                    "correct": sum(1 for a in answers if a.correct),
                    "answered": len(answers),
                    "players": len(self.players),
                }
            )
        return out


async def _safe_send(ws: WebSocket, text: str) -> None:
    with contextlib.suppress(Exception):
        await ws.send_text(text)


# ----------------------------------------------------------------------------- kayıt


class Registry:
    def __init__(self) -> None:
        self.sessions: dict[str, LiveSession] = {}

    def _new_pin(self) -> str:
        for _ in range(100):
            pin = f"{secrets.randbelow(900000) + 100000}"
            if pin not in self.sessions:
                return pin
        raise LiveError("PIN_GENERATION_FAILED", "Es konnte keine PIN erzeugt werden.")

    def cleanup(self) -> None:
        now = time.monotonic()
        for pin, s in list(self.sessions.items()):
            if now - s.created > SESSION_TTL_SECONDS:
                s.stop()
                del self.sessions[pin]

    def create(self, **kwargs) -> LiveSession:
        self.cleanup()
        session = LiveSession(pin=self._new_pin(), **kwargs)
        self.sessions[session.pin] = session
        return session

    def get(self, pin: str) -> LiveSession | None:
        return self.sessions.get(pin)

    def remove(self, pin: str) -> None:
        s = self.sessions.pop(pin, None)
        if s:
            s.stop()

    def of_teacher(self, teacher_id: uuid.UUID) -> list[LiveSession]:
        self.cleanup()
        return sorted(
            (s for s in self.sessions.values() if s.teacher_id == teacher_id),
            key=lambda s: s.created_at,
            reverse=True,
        )

    def open_for_classes(self, class_ids: set[uuid.UUID]) -> list[LiveSession]:
        """Öğrenci için: kendi sınıflarına bağlı, henüz bitmemiş (podyum öncesi) oturumlar."""
        self.cleanup()
        return sorted(
            (s for s in self.sessions.values() if s.class_id in class_ids and s.state != PODIUM),
            key=lambda s: s.created_at,
            reverse=True,
        )


ENDED_CODE = 4410  # oturum öğretmen tarafından bitirildi


async def end_session(session: LiveSession, registry_: Registry) -> None:
    """Herkese "ended" gönderir, bağlantıları 4410 ile kapatır, oturumu siler.

    Tahtadaki "Quiz beenden" ve öğretmen panelindeki "Sitzung beenden" aynı yolu kullanır;
    istemciler 4410'da yeniden bağlanmayı denemez.
    """
    socks = [s for p in session.players.values() for s in p.sockets] + list(session.hosts)
    for sock in socks:
        await _safe_send(sock, json.dumps({"type": "ended"}))
        with contextlib.suppress(Exception):  # zaten kapanmış olabilir
            await sock.close(code=ENDED_CODE)
    registry_.remove(session.pin)


registry = Registry()
