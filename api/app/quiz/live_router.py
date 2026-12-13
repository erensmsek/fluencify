"""Canlı quiz uç noktaları (P12-T02).

- POST /api/lehrkraft/quiz/{id}/live → oturum aç, 6 haneli PIN (öğretmen). Gövde isteğe bağlı:
       {"class_id": ...} → o sınıfın öğrencileri oturumu /klassen'de görür.
- GET  /api/lehrkraft/quiz-live      → öğretmenin açık oturumları ("Zur Tafel", yalnızca kendi).
- DELETE /api/lehrkraft/quiz-live/{pin} → oturumu bitir (tahtadaki "Quiz beenden" ile aynı).
- GET  /api/klassen/live-quiz        → öğrencinin sınıflarındaki açık oturumlar (yalnızca üye olduğu).
- GET  /api/quiz/live/{pin}          → PIN geçerli mi, başlık ve durum (herkese açık; telefonda PIN girişi).
- WS   /api/quiz/live/{pin}/host     → tahta ekranı (oturum çereziyle, yalnızca quiz'in öğretmeni).
       İstemci → {"type": "start" | "next" | "end"}
- WS   /api/quiz/live/{pin}/play     → telefon. İlk mesaj {"type": "join", "nickname", "token"?};
       sonra {"type": "answer", "option_id"}. Sunucu → {"type": "joined" | "state" | "error" | "ended"}.
Kapanış kodları: 4404 PIN geçersiz, 4401 oturum yok, 4403 yetki yok, 4410 öğretmen bitirdi.
"""

import json
import uuid
from datetime import datetime

import jwt
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user
from app.auth.models import User
from app.classes.deps import LEHRKRAFT_ROLES, require_lehrkraft
from app.classes.service import classes_of_member, get_own_class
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


class LiveIn(BaseModel):
    class_id: uuid.UUID | None = None


class LiveSessionOut(LiveOut):
    """Öğretmenin açık oturumu (panel, sınıf ve quiz sayfasında "Zur Tafel")."""

    quiz_id: uuid.UUID
    class_id: uuid.UUID | None
    class_name: str | None
    created_at: datetime


class StudentLiveOut(BaseModel):
    """Öğrencinin sınıfındaki açık oturum (doğru cevap veya oyuncu listesi içermez)."""

    pin: str
    title: str
    state: str
    class_name: str | None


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


def _session_out(s: live.LiveSession) -> LiveSessionOut:
    return LiveSessionOut(
        **_out(s).model_dump(),
        quiz_id=s.quiz_id,
        class_id=s.class_id,
        class_name=s.class_name,
        created_at=s.created_at,
    )


@router.post(
    "/api/lehrkraft/quiz/{quiz_id}/live",
    response_model=LiveSessionOut,
    status_code=status.HTTP_201_CREATED,
)
def start_live(
    quiz_id: uuid.UUID,
    body: LiveIn | None = None,
    user: User = Depends(require_lehrkraft),
    db: Session = Depends(get_db),
) -> LiveSessionOut:
    quiz = get_own_quiz(db, user, quiz_id)
    klass = get_own_class(db, user, body.class_id) if body and body.class_id else None
    session = live.registry.create(
        quiz_id=quiz.id,
        teacher_id=user.id,
        title=quiz.title,
        questions=list(quiz.questions),
        seconds=quiz.question_seconds,
        on_finish=_save_run,
        class_id=klass.id if klass else None,
        class_name=klass.name if klass else None,
    )
    return _session_out(session)


@router.get("/api/lehrkraft/quiz-live", response_model=list[LiveSessionOut])
def my_live_sessions(user: User = Depends(require_lehrkraft)) -> list[LiveSessionOut]:
    return [_session_out(s) for s in live.registry.of_teacher(user.id)]


@router.delete("/api/lehrkraft/quiz-live/{pin}", status_code=status.HTTP_204_NO_CONTENT)
async def end_live(pin: str, user: User = Depends(require_lehrkraft)) -> None:
    session = live.registry.get(pin.strip())
    if session is None:
        raise AppError(404, "QUIZ_PIN_INVALID", "Zu dieser PIN läuft kein Quiz.")
    if session.teacher_id != user.id:
        raise AppError(403, "FORBIDDEN", "Dafür haben Sie keine Berechtigung.")
    async with session.lock:
        await live.end_session(session, live.registry)


@router.get("/api/klassen/live-quiz", response_model=list[StudentLiveOut])
def my_class_live_sessions(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[StudentLiveOut]:
    class_ids = {klass.id for klass, _ in classes_of_member(db, user)}
    return [
        StudentLiveOut(pin=s.pin, title=s.title, state=s.state, class_name=s.class_name)
        for s in live.registry.open_for_classes(class_ids)
    ]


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
                        await live.end_session(session, live.registry)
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
