from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid
from ..core.database import get_db
from ..schemas.chat import (
    ChatSessionCreate,
    ChatSessionResponse,
    ChatMessageCreate,
    ChatHistoryResponse,
    ChatResponse
)
from ..services.rag_service import RAGService
from ..services.document_service import DocumentService
from ..models.chat import ChatSession, ChatMessage, MessageType
from ..utils.dependencies import get_current_user
from ..models.user import User

router = APIRouter(prefix="/chat", tags=["chat"])
rag_service = RAGService()
document_service = DocumentService()


@router.post("/sessions", response_model=ChatSessionResponse)
def create_chat_session(
    session_data: ChatSessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new chat session"""
    # Verify document belongs to user
    document_service.get_document(db,
                                  session_data.document_id, current_user.id)

    session = ChatSession(
        user_id=current_user.id,
        document_id=session_data.document_id
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/sessions", response_model=List[ChatSessionResponse])
def get_chat_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all chat sessions for the current user"""
    sessions = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id).all()
    return sessions


@router.post("/sessions/{session_id}/messages", response_model=ChatResponse)
def send_message(
    session_id: uuid.UUID,
    message_data: ChatMessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send a message and get AI response"""
    # Verify session belongs to user
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )

    # Save user message
    user_message = ChatMessage(
        session_id=session_id,
        user_id=current_user.id,
        message_type=MessageType.USER,
        content=message_data.content
    )
    db.add(user_message)
    db.commit()

    # Generate AI response
    rag_response = rag_service.generate_response(
        db=db,
        query=message_data.content,
        user_id=current_user.id,
        document_id=session.document_id
    )

    # Save AI message
    ai_message = ChatMessage(
        session_id=session_id,
        user_id=current_user.id,
        message_type=MessageType.ASSISTANT,
        content=rag_response["message"]
    )
    db.add(ai_message)
    db.commit()

    return ChatResponse(
        message=rag_response["message"],
        sources=rag_response["sources"]
    )


@router.get("/sessions/{session_id}/messages",
            response_model=ChatHistoryResponse)
def get_chat_history(
    session_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get chat history for a session"""
    # Verify session belongs to user
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == current_user.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )

    messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id
    ).order_by(ChatMessage.timestamp).all()

    return ChatHistoryResponse(messages=messages, total=len(messages))
