from sqlalchemy.orm import Session
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from ..services.vector_service import VectorService
from ..core.config import settings
from ..core.logger import log_info, log_error, log_warning
import uuid


class RAGService:
    def __init__(self):
        self.vector_service = VectorService()
        self.llm = ChatOpenAI(
            openai_api_key=settings.openai_api_key,
            model_name=settings.openai_chat_model,
            temperature=settings.llm_temperature
        )

    def generate_response(
        self,
        db: Session,
        query: str,
        user_id: uuid.UUID,
        document_id: uuid.UUID = None
    ) -> dict:
        """Generate response using RAG pipeline"""
        log_info(f"RAG query from user {user_id}: {query[:100]}...")

        chunks_with_scores = self.vector_service.similarity_search(
            db=db,
            query=query,
            user_id=user_id,
            document_id=document_id,
            limit=settings.similarity_search_limit
        )

        if not chunks_with_scores:
            log_warning(f"No relevant chunks found for query: {query[:50]}...")
            return {
                "message": """I couldn't find any relevant information
                    in your documents to answer this question.""",
                "sources": []
            }

        context_chunks = []
        sources = []

        for chunk, score in chunks_with_scores:
            context_chunks.append(chunk.chunk_text)
            source_info = f"Document: {chunk.chunk_metadata.get('filename', 'Unknown')} (Chunk {chunk.chunk_index + 1})"
            sources.append(source_info)

        context = "\n\n".join(context_chunks)

        system_prompt = """
        You are a helpful AI assistant that answers
        questions based on the provided context.
        Use only the information from the context to answer the question.
        If the context doesn't contain enough information to answer the
        question, say so clearly.Be concise and accurate in your responses.
        """

        human_prompt = f"""Context:
        {context}

        Question: {query}

        Answer:"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_prompt)
        ]

        try:
            log_info(f"Generating LLM response for user {user_id}")
            response = self.llm.invoke(messages)
            answer = response.content
            log_info(f"LLM response generated successfully for user {user_id}")
        except Exception as e:
            log_error(f"LLM response generation failed: {str(e)}")
            return {
                "message": f"Error generating response: {str(e)}",
                "sources": []
            }

        return {
            "message": answer,
            "sources": sources[:settings.max_sources_returned]
        }
