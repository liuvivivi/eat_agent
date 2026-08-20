from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PersonaOut(BaseModel):
    id: str
    name: str
    avatar: str
    description: str


class ConversationCreate(BaseModel):
    persona_id: str


class ConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    persona_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    last_message: str | None = None


class MessageCreate(BaseModel):
    content: str


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    conversation_id: int
    role: str
    content: str
    created_at: datetime
