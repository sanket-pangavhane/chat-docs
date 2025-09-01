from pydantic import BaseModel
from typing import List
from datetime import datetime
import uuid
from ..models.chat import MessageType


class ChatSessionCreate(BaseModel):
    document_id: uuid.UUID


class ChatSessionResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    document_id: uuid.UUID
    created_at: datetime

    class Config:
        from_attributes = True


class ChatMessageCreate(BaseModel):
    content: str


class ChatMessageResponse(BaseModel):
    id: uuid.UUID
    session_id: uuid.UUID
    user_id: uuid.UUID
    message_type: MessageType
    content: str
    timestamp: datetime

    class Config:
        from_attributes = True


class ChatHistoryResponse(BaseModel):
    messages: List[ChatMessageResponse]
    total: int


class ChatResponse(BaseModel):
    message: str
    sources: List[str] = []
