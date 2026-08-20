import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..core.db import SessionLocal, get_db
from ..llm.deepseek import stream_chat
from ..models import Conversation, Message
from ..personas import PERSONA_BY_ID
from ..schemas import MessageCreate, MessageOut

router = APIRouter()


@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageOut])
async def list_messages(conversation_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.id)
    )
    return result.scalars().all()


@router.post("/conversations/{conversation_id}/messages")
async def send_message(
    conversation_id: int, payload: MessageCreate, db: AsyncSession = Depends(get_db)
):
    if not settings.deepseek_api_key:
        raise HTTPException(status_code=500, detail="服务端未配置 DEEPSEEK_API_KEY")

    conv = await db.get(Conversation, conversation_id)
    if conv is None:
        raise HTTPException(status_code=404, detail="会话不存在")

    persona = PERSONA_BY_ID.get(conv.persona_id)
    if persona is None:
        raise HTTPException(status_code=404, detail="角色不存在")

    # 保存用户消息，并刷新会话时间（用于列表排序）
    now = datetime.now(timezone.utc)
    db.add(Message(conversation_id=conversation_id, role="user", content=payload.content))
    conv.updated_at = now
    await db.commit()

    # 取最近 N 条历史（含刚保存的用户消息），转为正序
    hist_result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.id.desc())
        .limit(settings.max_history_messages)
    )
    history = hist_result.scalars().all()[::-1]
    messages = [{"role": m.role, "content": m.content} for m in history]

    async def event_stream():
        chunks: list[str] = []
        try:
            async for chunk in stream_chat(persona, messages):
                chunks.append(chunk)
                yield f"data: {json.dumps({'delta': chunk}, ensure_ascii=False)}\n\n"

            content = "".join(chunks)
            # 流结束后用独立会话落库，避免复用请求级 session 的生命周期问题
            async with SessionLocal() as s:
                s.add(Message(conversation_id=conversation_id, role="assistant", content=content))
                c = await s.get(Conversation, conversation_id)
                if c is not None:
                    c.updated_at = datetime.now(timezone.utc)
                await s.commit()

            yield f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n"
        except Exception as exc:  # noqa: BLE001
            yield f"data: {json.dumps({'error': str(exc)}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # 关闭 nginx 缓冲，保证流式
        },
    )
