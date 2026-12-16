"""Nova AI conversation and messaging routes."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db, utcnow
from ..deps import get_current_user
from ..models import Conversation, Message, User
from . import service

router = APIRouter(prefix="/chat", tags=["chat"])


class ConversationCreate(BaseModel):
    title: str = Field(default="New chat", max_length=200)
    mode: str = "chat"
    subject: str = ""
    document_ids: list[str] = Field(default_factory=list)


class MessageCreate(BaseModel):
    content: str = Field(min_length=1)
    provider: str
    model: str | None = None
    language: str = "English"


class RegenerateRequest(BaseModel):
    provider: str
    model: str | None = None
    language: str = "English"


class RenameRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)


def find_conversation(db, conversation_id, user):
    conv = db.scalar(
        select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user.id,
        )
    )

    if not conv:
        raise HTTPException(404, "Conversation not found.")

    return conv


def message_data(message):
    return {
        "id": message.id,
        "role": message.role,
        "content": message.content,
        "provider": message.provider,
        "model": message.model,
        "latency_ms": message.latency_ms,
        "created_at": message.created_at,
    }


@router.get("/conversations")
def list_conversations(
    q: str = "",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stmt = select(Conversation).where(
        Conversation.user_id == user.id
    )

    if q:
        stmt = stmt.where(Conversation.title.ilike(f"%{q}%"))

    rows = db.scalars(
        stmt.order_by(Conversation.updated_at.desc())
    ).all()

    return [
        {
            "id": c.id,
            "title": c.title,
            "mode": c.mode,
            "subject": c.subject,
            "updated_at": c.updated_at,
        }
        for c in rows
    ]


@router.post("/conversations")
def create_conversation(
    body: ConversationCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if body.mode not in ("chat", "code", "mentor"):
        raise HTTPException(400, "Invalid conversation mode.")

    conv = Conversation(
        user_id=user.id,
        title=body.title,
        mode=body.mode,
        subject=body.subject,
        document_ids=",".join(body.document_ids),
    )

    db.add(conv)
    db.commit()
    db.refresh(conv)

    return {
        "id": conv.id,
        "title": conv.title,
        "mode": conv.mode,
        "subject": conv.subject,
    }


@router.get("/conversations/{conversation_id}/messages")
def get_messages(
    conversation_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = find_conversation(db, conversation_id, user)

    rows = db.scalars(
        select(Message)
        .where(Message.conversation_id == conv.id)
        .order_by(Message.created_at)
    ).all()

    return [message_data(m) for m in rows]


@router.post("/conversations/{conversation_id}/messages")
async def send_message(
    conversation_id: str,
    body: MessageCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = find_conversation(db, conversation_id, user)

    user_message = Message(
        conversation_id=conv.id,
        user_id=user.id,
        role="user",
        content=body.content,
    )

    db.add(user_message)
    db.commit()
    db.refresh(user_message)

    try:
        reply = await service.generate_reply(
            db,
            user,
            conv,
            body.provider,
            body.model,
            body.language,
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(502, f"AI response failed: {str(e)}")

    return {
        "user_message": message_data(user_message),
        "assistant_message": message_data(reply),
    }


@router.post("/conversations/{conversation_id}/regenerate")
async def regenerate_response(
    conversation_id: str,
    body: RegenerateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = find_conversation(db, conversation_id, user)

    last_message = db.scalar(
        select(Message)
        .where(
            Message.conversation_id == conv.id,
            Message.role == "assistant",
        )
        .order_by(Message.created_at.desc())
    )

    if last_message:
        db.delete(last_message)
        db.commit()

    try:
        reply = await service.generate_reply(
            db,
            user,
            conv,
            body.provider,
            body.model,
            body.language,
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(502, f"Regeneration failed: {str(e)}")

    return {"assistant_message": message_data(reply)}


@router.patch("/conversations/{conversation_id}")
def rename_conversation(
    conversation_id: str,
    body: RenameRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = find_conversation(db, conversation_id, user)
    conv.title = body.title
    conv.updated_at = utcnow()
    db.commit()

    return {"success": True, "title": conv.title}


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = find_conversation(db, conversation_id, user)
    db.delete(conv)
    db.commit()

    return {"success": True}


@router.post("/conversations/{conversation_id}/clear")
def clear_conversation(
    conversation_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = find_conversation(db, conversation_id, user)

    rows = db.scalars(
        select(Message).where(Message.conversation_id == conv.id)
    ).all()

    for message in rows:
        db.delete(message)

    conv.updated_at = utcnow()
    db.commit()

    return {"success": True}