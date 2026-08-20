from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import delete, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.db import get_db
from ..models import Conversation, Message
from ..personas import PERSONA_BY_ID
from ..schemas import ConversationCreate, ConversationOut

router = APIRouter()


async def _to_out(conv: Conversation, db: AsyncSession) -> ConversationOut:
    last = await db.execute(
        select(Message)
        .where(Message.conversation_id == conv.id)
        .order_by(desc(Message.id))
        .limit(1)
    )
    msg = last.scalar_one_or_none()
    return ConversationOut(
        id=conv.id,
        persona_id=conv.persona_id,
        title=conv.title,
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        last_message=msg.content if msg else None,
    )


@router.get("/conversations", response_model=list[ConversationOut])
async def list_conversations(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Conversation).order_by(desc(Conversation.updated_at)))
    convs = result.scalars().all()
    return [await _to_out(c, db) for c in convs]


@router.post("/conversations", response_model=ConversationOut, status_code=201)
async def get_or_create_conversation(payload: ConversationCreate, db: AsyncSession = Depends(get_db)):
    if payload.persona_id not in PERSONA_BY_ID:
        raise HTTPException(status_code=404, detail="角色不存在")

    # 微信式：每个角色一条持续对话，已存在则复用
    existing = await db.execute(
        select(Conversation)
        .where(Conversation.persona_id == payload.persona_id)
        .order_by(Conversation.id)
        .limit(1)
    )
    conv = existing.scalar_one_or_none()
    if conv is None:
        conv = Conversation(
            persona_id=payload.persona_id,
            title=PERSONA_BY_ID[payload.persona_id].name,
        )
        db.add(conv)
        await db.commit()
        await db.refresh(conv)

    return await _to_out(conv, db)


@router.delete("/conversations/{conversation_id}", status_code=204)
async def delete_conversation(conversation_id: int, db: AsyncSession = Depends(get_db)):
    conv = await db.get(Conversation, conversation_id)
    if conv is None:
        raise HTTPException(status_code=404, detail="会话不存在")

    await db.execute(delete(Message).where(Message.conversation_id == conversation_id))
    await db.delete(conv)
    await db.commit()
    return Response(status_code=204)
