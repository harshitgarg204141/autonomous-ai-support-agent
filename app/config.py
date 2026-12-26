from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    database_url: str = "postgresql://support_user:support_pass@localhost:5432/support_agent_db"
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "support_kb"
    refund_approval_threshold: float = 50.0

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
