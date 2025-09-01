from pydantic import BaseModel
from typing import List
from datetime import datetime
import uuid
from ..models.document import ProcessingStatus


class DocumentBase(BaseModel):
    filename: str


class DocumentCreate(DocumentBase):
    pass


class DocumentResponse(DocumentBase):
    id: uuid.UUID
    user_id: uuid.UUID
    file_size: int
    processing_status: ProcessingStatus
    upload_date: datetime

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    documents: List[DocumentResponse]
    total: int
