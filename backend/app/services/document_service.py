import os
import uuid
import hashlib
from typing import List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status, UploadFile
from ..models.document import Document, ProcessingStatus
from ..utils.pdf_processor import PDFProcessor
from ..services.vector_service import VectorService
from ..core.config import settings
from ..core.logger import log_info, log_error, log_warning


class DocumentService:
    def __init__(self):
        self.pdf_processor = PDFProcessor()
        self.vector_service = VectorService()

    def upload_document(self, db: Session,
                        file: UploadFile, user_id: uuid.UUID) -> Document:
        """Upload and process a PDF document"""
        log_info(f"Document upload: {file.filename} for user {user_id}")

        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            log_warning(f"Invalid file type attempted: {file.filename}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are allowed"
            )

        # Validate file size
        if file.size > settings.max_file_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"""File size exceeds maximum limit of
                {settings.max_file_size} bytes"""
            )

        # Create upload directory if it doesn't exist
        os.makedirs(settings.upload_dir, exist_ok=True)

        # Generate unique filename
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(settings.upload_dir, unique_filename)

        # Read file content and calculate hash
        try:
            content = file.file.read()
            file_hash = hashlib.sha256(content).hexdigest()

            # Check for duplicate based on hash and user
            try:
                existing_doc = db.query(Document).filter(
                    Document.user_id == user_id,
                    Document.file_hash == file_hash
                ).first()

                if existing_doc:
                    log_warning(f"Duplicate file: {existing_doc.filename}")
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=f"""
                        File already uploaded: {existing_doc.filename}
                        """
                    )
            except AttributeError:
                # file_hash column doesn't exist yet
                pass

            # Save file
            with open(file_path, "wb") as buffer:
                buffer.write(content)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error saving file: {str(e)}"
            )

        # Create document record
        document = Document(
            user_id=user_id,
            filename=file.filename,
            file_path=file_path,
            file_size=file.size,
            file_hash=file_hash,
            processing_status=ProcessingStatus.PENDING
        )
        db.add(document)
        db.commit()
        db.refresh(document)

        # Process document asynchronously (in a real app, use Celery)
        try:
            log_info(f"Starting document processing: {document.filename}")
            self._process_document(db, document)
            log_info(f"Document processing completed: {document.filename}")
        except Exception as e:
            log_error(f"Processing failed: {document.filename} - {str(e)}")
            # Update status to failed
            document.processing_status = ProcessingStatus.FAILED
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error processing document: {str(e)}"
            )

        return document

    def _process_document(self, db: Session, document: Document):
        """Process document and store chunks"""
        # Update status to processing
        document.processing_status = ProcessingStatus.PROCESSING
        db.commit()

        # Process PDF and extract chunks
        chunks = self.pdf_processor.process_pdf(
            document.file_path,
            metadata={"document_id": str(document.id),
                      "filename": document.filename}
        )

        # Convert LangChain documents to dict format
        chunk_dicts = [
            {
                "text": chunk.page_content,
                "metadata": chunk.metadata
            }
            for chunk in chunks
        ]

        # Store chunks with embeddings
        self.vector_service.store_chunks(db, chunk_dicts,
                                         document.id, document.user_id)

        # Update status to completed
        document.processing_status = ProcessingStatus.COMPLETED
        db.commit()

    def get_user_documents(self, db: Session,
                           user_id: uuid.UUID) -> List[Document]:
        """Get all documents for a user"""
        return db.query(Document).filter(Document.user_id == user_id).all()

    def get_document(self, db: Session,
                     document_id: uuid.UUID,
                     user_id: uuid.UUID) -> Document:
        """Get a specific document (with user isolation)"""
        document = db.query(Document).filter(
            Document.id == document_id,
            Document.user_id == user_id
        ).first()

        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        return document

    def delete_document(self, db: Session,
                        document_id: uuid.UUID,
                        user_id: uuid.UUID):
        """Delete a document and its chunks"""
        document = self.get_document(db, document_id, user_id)
        log_info(f"Deleting document: {document.filename} for user {user_id}")

        try:
            if os.path.exists(document.file_path):
                os.remove(document.file_path)
                log_info(f"File deleted from disk: {document.file_path}")
        except Exception as e:
            log_warning(f"Failed delete file: {document.file_path} - {str(e)}")

        self.vector_service.delete_document_chunks(db, document_id, user_id)
        log_info(f"Vector chunks deleted for document: {document.filename}")

        db.delete(document)
        db.commit()
        log_info(f"Document deleted successfully: {document.filename}")
