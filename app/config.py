from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PDF-Based RAG Question-Answering System"
    database_url: str
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "gemma3:1b"
    top_k: int = 4
    chunk_size: int = 700
    chunk_overlap: int = 100

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
