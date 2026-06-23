from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str = ""
    anthropic_api_key: str = ""

    pinecone_api_key: str = ""
    pinecone_index_name: str = "rag-financial-dev"
    pinecone_cloud: str = "aws"
    pinecone_region: str = "us-east-1"
    embedding_dimension: int = 1536

    audit_db_url: str = "sqlite:///./audit.db"

    openai_chat_model: str = "gpt-4o"
    openai_embedding_model: str = "text-embedding-3-small"
    anthropic_model: str = "claude-3-5-sonnet-20241022"


settings = Settings()
