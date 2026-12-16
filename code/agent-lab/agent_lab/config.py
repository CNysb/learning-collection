from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="AGENT_LAB_", env_file=".env", extra="ignore"
    )

    ollama_url: str = "http://localhost:11434/api/chat"
    model: str = "qwen3.5:9b"
    first_token_timeout: float = 10.0
    heartbeat_interval: float = 15.0


settings = Settings()
