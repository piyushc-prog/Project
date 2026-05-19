from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):

    DATABASE_URL: str

    LLM_PROVIDER: str = "openrouter"

    # OpenRouter
    OPENROUTER_API_KEY: Optional[str] = None

    # HuggingFace
    HUGGINGFACE_API_KEY: Optional[str] = None
    HF_MODEL: Optional[str] = None

    # Azure OpenAI
    AZURE_OPENAI_API_KEY: Optional[str] = None
    AZURE_OPENAI_ENDPOINT: Optional[str] = None
    AZURE_OPENAI_DEPLOYMENT: Optional[str] = None

    # Ollama (local — no key needed)
    OLLAMA_MODEL: Optional[str] = "llama3"
    OLLAMA_BASE_URL: Optional[str] = "http://localhost:11434"

    class Config:
        env_file = ".env"


settings = Settings()
