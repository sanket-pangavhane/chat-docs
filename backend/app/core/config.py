from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database - support both individual fields and direct URL
    database_url: Optional[str] = None
    postgres_db: Optional[str] = None
    postgres_user: Optional[str] = None
    postgres_password: Optional[str] = None
    postgres_host: str = "localhost"
    postgres_port: int = 5433

    # JWT
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # OpenAI
    openai_api_key: str
    openai_chat_model: str = "gpt-3.5-turbo"
    openai_embedding_model: str = "text-embedding-ada-002"
    llm_temperature: float = 0.7

    # RAG Settings
    chunk_size: int = 1000
    chunk_overlap: int = 200
    similarity_search_limit: int = 5
    max_sources_returned: int = 3

    # Vector Settings
    embedding_dimension: int = 1536

    # File Upload
    upload_dir: str = "./uploads"
    max_file_size: int = 10485760

    # Environment
    environment: str = "development"

    def get_database_url(self) -> str:
        """Get database URL, preferring direct URL over individual components"""
        if self.database_url:
            return self.database_url

        if not all([self.postgres_db, self.postgres_user, self.postgres_password]):
            raise ValueError("Either DATABASE_URL or all postgres_* fields must be provided")

        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"

    class Config:
        env_file = ".env"


settings = Settings()
