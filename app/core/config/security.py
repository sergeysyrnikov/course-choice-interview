"""Security-related settings."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class SecuritySettings(BaseSettings):
    """API access control settings."""

    api_key: str = Field(
        "",
        description="API-ключ для доступа к защищённым эндпойнтам",
    )

    model_config = SettingsConfigDict(
        env_prefix="SECURITY_",
    )
