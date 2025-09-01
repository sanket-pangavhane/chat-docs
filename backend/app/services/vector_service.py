from typing import List, Tuple
from sqlalchemy.orm import Session
from ..models.document_chunk import DocumentChunk
from ..utils.embeddings import EmbeddingService
from ..core.config import settings
from ..core.logger import log_info
import uuid


class VectorService:
    def __init__(self):
        self.embedding_service = EmbeddingService()

    def store_chunks(self, db: Session, chunks: List[dict],
                     document_id: uuid.UUID, user_id: uuid.UUID):
        """Store document chunks with embeddings in the database"""
        log_info(f"Storing {len(chunks)} chunks for document {document_id}")

        texts = [chunk["text"] for chunk in chunks]
        embeddings = self.embedding_service.get_embeddings(texts)

        db_chunks = []
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            db_chunk = DocumentChunk(
                document_id=document_id,
                user_id=user_id,
                chunk_text=chunk["text"],
                chunk_index=i,
                embedding=embedding,
                chunk_metadata=chunk.get("metadata", {})
            )
            db_chunks.append(db_chunk)

        db.add_all(db_chunks)
        db.commit()
        log_info(f"Successfully stored {len(db_chunks)} chunks in database")
        return db_chunks

    def similarity_search(
        self,
        db: Session,
        query: str,
        user_id: uuid.UUID,
        document_id: uuid.UUID = None,
        limit: int = None
    ) -> List[Tuple[DocumentChunk, float]]:
        """Perform similarity search using pgvector"""
        log_info(f"Vector search for user {user_id}: {query[:50]}...")

        query_embedding = self.embedding_service.get_embedding(query)

        # Use SQLAlchemy ORM with pgvector distance operator

        query_obj = db.query(
            DocumentChunk,
            DocumentChunk.embedding.cosine_distance(
                query_embedding).label('distance')
        ).filter(DocumentChunk.user_id == user_id)

        # Add document filter if specified
        if document_id:
            query_obj = query_obj.filter(
                DocumentChunk.document_id == document_id)

        # Order by distance and limit results
        search_limit = limit or settings.similarity_search_limit
        results = query_obj.order_by(
            DocumentChunk.embedding.cosine_distance(
                query_embedding).label('distance')
        ).limit(search_limit).all()

        # Convert to the expected format
        chunks_with_scores = [(chunk, distance) for chunk, distance in results]
        log_info(f"Found {len(chunks_with_scores)} relevant chunks")
        return chunks_with_scores

    def delete_document_chunks(self, db: Session,
                               document_id: uuid.UUID,
                               user_id: uuid.UUID):
        """Delete all chunks for a document (with user isolation)"""
        log_info(f"Deleting chunks for document {document_id}")

        deleted_count = db.query(DocumentChunk).filter(
            DocumentChunk.document_id == document_id,
            DocumentChunk.user_id == user_id
        ).delete()
        db.commit()
        log_info(f"Deleted {deleted_count} chunks from database")
