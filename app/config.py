"""Loyihaning markaziy sozlamalari. .env faylidan o'qiydi."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database
    DATABASE_URL: str = "sqlite:///./freight.db"

    # OpenAI
    OPENAI_API_KEY: str = ""

    # Generator
    GENERATOR_MIN_INTERVAL_SECONDS: int = 60
    GENERATOR_MAX_INTERVAL_SECONDS: int = 600
    GENERATOR_ENABLED: bool = True

    # Agent
    AGENT_TOP_N: int = 5
    AGENT_MAX_RADIUS_KM: int = 500

    @property
    def llm_enabled(self) -> bool:
        """OpenAI key bor bo'lsa, LLM normalizatsiya yoqiladi."""
        return bool(self.OPENAI_API_KEY)


settings = Settings()
