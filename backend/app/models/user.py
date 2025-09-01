from sqlalchemy import Column, String, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from ..core.database import Base, CASCADE_DELETE_ORPHAN


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now())

    # Relationships
    documents = relationship("Document", back_populates="user",
                             cascade=CASCADE_DELETE_ORPHAN)
    chat_sessions = relationship("ChatSession", back_populates="user",
                                 cascade=CASCADE_DELETE_ORPHAN)
    chat_messages = relationship("ChatMessage", back_populates="user",
                                 cascade=CASCADE_DELETE_ORPHAN)
    document_chunks = relationship("DocumentChunk", back_populates="user",
                                   cascade=CASCADE_DELETE_ORPHAN)
