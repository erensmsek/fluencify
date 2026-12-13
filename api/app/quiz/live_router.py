"""Canlı quiz uç noktaları (P12-T02).

- POST /api/lehrkraft/quiz/{id}/live → oturum aç, 6 haneli PIN (öğretmen).
- GET  /api/quiz/live/{pin}          → PIN geçerli mi, başlık ve durum (herkese açık; telefonda PIN girişi).
- WS   /api/quiz/live/{pin}/host     → tahta ekranı (oturum çereziyle, yalnızca quiz'in öğretmeni).
       İstemci → {"type": "start" | "next" | "end"}
- WS   /api/quiz/live/{pin}/play     → telefon. İlk mesaj {"type": "join", "nickname", "token"?};
       sonra {"type": "answer", "option_id"}. Sunucu → {"type": "joined" | "state" | "error" | "ended"}.
Kapanış kodları: 4404 PIN geçersiz, 4401 oturum yok, 4403 yetki yok.
"""

import contextlib
import json
import uuid

import jwt
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth.models import User
from app.classes.deps import LEHRKRAFT_ROLES, require_lehrkraft
from app.core.config import get_settings
from app.core.db import SessionLocal, get_db
from app.core.errors import AppError
from app.core.security import decode_access_token
from app.quiz import live
from app.quiz.models import QuizRun
from app.quiz.router import get_own_quiz

router = APIRouter(tags=["quiz-live"])


class LiveOut(BaseModel):
    pin: str
    title: str
    state: str
    players: int


def _save_run(session: live.LiveSession) -> None:
    """Podyuma gelince sıralamayı ve soru istatistiklerini kaydeder."""
    leaderboard = [
        {"rank": i + 1, "nickname": p.nickname, "score": p.score, "correct": p.correct_count}
        for i, p in enumerate(session.ranking())
    ]
    with SessionLocal() as db:
        db.add(
            QuizRun(
                quiz_id=session.quiz_id,
                started_at=session.started_at,
                leaderboard=leaderboard,
                question_stats=session.stats(),
            )
        )
        db.commit()


def _out(s: live.LiveSession) -> LiveOut:
    return LiveOut(pin=s.pin, title=s.title, state=s.state, players=len(s.players))


@router.post(
    "/api/lehrkraft/quiz/{quiz_id}/live",
    response_model=LiveOut,
    status_code=status.HTTP_201_CREATED,
)
def start_live(
    quiz_id: uuid.UUID, user: User = Depends(require_lehrkraft), db: Session = Depends(get_db)
) -> LiveOut:
    quiz = get_own_quiz(db, user, quiz_id)
    session = live.registry.create(
        quiz_id=quiz.id,
        teacher_id=user.id,
        title=quiz.title,
        questions=list(quiz.questions),
        seconds=quiz.question_seconds,
        on_finish=_save_run,
    )
    return _out(session)


@router.get("/api/quiz/live/{pin}", response_model=LiveOut)
def live_info(pin: str) -> LiveOut:
    s = live.registry.get(pin.strip())
    if s is None:
        raise AppError(404, "QUIZ_PIN_INVALID", "Zu dieser PIN läuft kein Quiz.")
    return _out(s)


def _ws_user(ws: WebSocket) -> User | None:
    token = ws.cookies.get(get_settings().cookie_name)
    if not token:
        return None
    try:
        user_id = uuid.UUID(decode_access_token(token)["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        return None
    with SessionLocal() as db:
        return db.get(User, user_id)


async def _receive(ws: WebSocket) -> dict:
    try:
        data = json.loads(await ws.receive_text())
    except (ValueError, TypeError):
        return {}
    return data if isinstance(data, dict) else {}


async def _error(ws: WebSocket, e: live.LiveError) -> None:
    await ws.send_text(json.dumps({"type": "error", "code": e.code, "message": e.message}))


ENDED = 4410  # oturum öğretmen tarafından bitirildi


async def _safe_close(ws: WebSocket, code: int) -> None:
    with contextlib.suppress(Exception):  # zaten kapanmış olabilir
        await ws.close(code=code)


@router.websocket("/api/quiz/live/{pin}/host")
async def host_socket(ws: WebSocket, pin: str) -> None:
    session = live.registry.get(pin)
    await ws.accept()
    if session is None:
        await ws.close(code=4404)
        return
    user = _ws_user(ws)
    if user is None:
        await ws.close(code=4401)
        return
    if user.id != session.teacher_id or user.role not in LEHRKRAFT_ROLES:
        await ws.close(code=4403)
        return
    session.hosts.add(ws)
    await ws.send_text(json.dumps(session.host_view()))
    try:
        while True:
            msg = await _receive(ws)
            action = msg.get("type")
            async with session.lock:
                try:
                    if action == "start":
                        session.start()
                    elif action == "next":
                        session.next()
                    elif action == "end":
                        # Herkese "ended" + 4410 ile kapat: istemciler yeniden bağlanmayı denemez.
                        socks = [s for p in session.players.values() for s in p.sockets]
                        socks += [h for h in session.hosts if h is not ws]
                        for sock in [*socks, ws]:
                            await live._safe_send(sock, json.dumps({"type": "ended"}))
                            await _safe_close(sock, ENDED)
                        live.registry.remove(pin)
                        return
                    else:
                        continue
                except live.LiveError as e:
                    await _error(ws, e)
                    continue
                session.schedule_timer()
                await session.broadcast()
    except WebSocketDisconnect:
        pass
    finally:
        session.hosts.discard(ws)


@router.websocket("/api/quiz/live/{pin}/play")
async def player_socket(ws: WebSocket, pin: str) -> None:
    session = live.registry.get(pin)
    await ws.accept()
    if session is None:
        await ws.close(code=4404)
        return
    player: live.Player | None = None
    try:
        # Katılım: takma ad alınana kadar (ör. "NICK_TAKEN") tekrar denenebilir.
        while player is None:
            msg = await _receive(ws)
            if msg.get("type") != "join":
                continue
            async with session.lock:
                try:
                    player = session.join(str(msg.get("nickname") or ""), msg.get("token") or None)
                except live.LiveError as e:
                    await _error(ws, e)
                    continue
                player.sockets.add(ws)
                await ws.send_text(
                    json.dumps(
                        {"type": "joined", "token": player.token, "nickname": player.nickname}
                    )
                )
                await session.broadcast()
        while True:
            msg = await _receive(ws)
            if msg.get("type") != "answer":
                continue
            async with session.lock:
                try:
                    everyone = session.answer(player, str(msg.get("option_id") or ""))
                except live.LiveError as e:
                    await _error(ws, e)
                    continue
                if everyone:
                    session.reveal()
                    session.stop()
                await session.broadcast()
    except WebSocketDisconnect:
        pass
    finally:
        if player is not None:
            player.sockets.discard(ws)
            if live.registry.get(pin) is session:
                async with session.lock:
                    await session.broadcast()
