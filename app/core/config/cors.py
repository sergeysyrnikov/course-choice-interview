"""CORS-specific settings."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class CORSSettings(BaseSettings):
    """CORS settings repository."""

    allow_origins: list[str] = Field(
        default_factory=lambda: ["*"],
        description="Разрешенные источники (origins)",
    )
    allow_credentials: bool = Field(
        True,
        description="Разрешить использование куки (credentials)",
    )
    allow_methods: list[str] = Field(
        default_factory=lambda: ["*"],
        description="Разрешенные HTTP-методы",
    )
    allow_headers: list[str] = Field(
        default_factory=lambda: ["*"],
        description="Разрешенные HTTP-заголовки",
    )

    model_config = SettingsConfigDict(
        env_prefix="CORS_",
    )
