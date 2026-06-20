"""OpenRouter LLM settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class OpenRouterSettings(BaseSettings):
    """Settings for the OpenRouter LLM client."""

    model_config = SettingsConfigDict(env_prefix="OPENROUTER_", case_sensitive=False, extra="ignore")

    api_key: str = ""
    model: str = "google/gemini-3-flash-preview"
    timeout: float = 30.0
