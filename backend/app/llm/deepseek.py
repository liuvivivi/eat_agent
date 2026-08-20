from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from ..config import settings
from ..personas import Persona

_client: AsyncOpenAI | None = None


def get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(
            api_key=settings.deepseek_api_key,
            base_url=settings.deepseek_base_url,
        )
    return _client


async def stream_chat(persona: Persona, messages: list[dict]) -> AsyncIterator[str]:
    """流式调用 DeepSeek，逐段产出文本。

    messages 是对话历史（含当前用户消息），system 提示词在这里统一前置。
    """
    full_messages = [{"role": "system", "content": persona.system_prompt}, *messages]
    model = persona.model or settings.deepseek_model

    stream = await get_client().chat.completions.create(
        model=model,
        messages=full_messages,
        temperature=persona.temperature,
        stream=True,
    )

    async for chunk in stream:
        if chunk.choices:
            delta = chunk.choices[0].delta
            if delta and delta.content:
                yield delta.content
