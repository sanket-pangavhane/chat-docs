from typing import List
from langchain_openai import OpenAIEmbeddings
from ..core.config import settings


class EmbeddingService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=settings.openai_api_key,
            model=settings.openai_embedding_model
        )

    def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for a list of texts"""
        return self.embeddings.embed_documents(texts)

    def get_embedding(self, text: str) -> List[float]:
        """Get embedding for a single text"""
        return self.embeddings.embed_query(text)
