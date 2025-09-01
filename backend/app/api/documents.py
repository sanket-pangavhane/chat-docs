from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..schemas.document import DocumentResponse, DocumentListResponse
from ..services.document_service import DocumentService
from ..utils.dependencies import get_current_user
from ..models.user import User
import uuid

router = APIRouter(prefix="/documents", tags=["documents"])
document_service = DocumentService()


@router.post("/upload", response_model=DocumentResponse)
def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload a PDF document"""
    document = document_service.upload_document(db, file, current_user.id)
    return document


@router.get("/", response_model=DocumentListResponse)
def get_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all documents for the current user"""
    documents = document_service.get_user_documents(db, current_user.id)
    return DocumentListResponse(documents=documents, total=len(documents))


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific document"""
    document = document_service.get_document(db, document_id, current_user.id)
    return document


@router.delete("/{document_id}")
def delete_document(
    document_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a document"""
    document_service.delete_document(db, document_id, current_user.id)
    return {"message": "Document deleted successfully"}
