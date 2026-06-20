"""Dependency injection container."""

from dependency_injector import containers, providers

from app.application.services.health_service import HealthService
from app.application.services.interview_service import InterviewService
from app.core.config.openrouter import OpenRouterSettings
from app.core.logging import setup_async_logging
from app.infrastructure.llm.openrouter_client import OpenRouterClient


class Container(containers.DeclarativeContainer):
    """Application DI container."""

    wiring_config = containers.WiringConfiguration(
        modules=[
            "app.interfaces.api.routes.health",
            "app.interfaces.api.routes.base",
            "app.interfaces.api.routes.interview",
            "app.app",
        ],
    )

    config = providers.Configuration()

    # Core infrastructure
    #    db_settings = providers.Singleton(DatabaseSettings)

    #    db = providers.Singleton(DatabaseManager, db_settings=db_settings)

    logger = providers.Singleton(setup_async_logging)

    # OpenRouter settings & client
    openrouter_settings = providers.Singleton(OpenRouterSettings)
    openrouter_client = providers.Singleton(OpenRouterClient, settings=openrouter_settings)

    # Services (defined early to pass to message handlers if needed)
    health_service = providers.Factory(HealthService)

    interview_service = providers.Factory(
        InterviewService,
        llm_client=openrouter_client,
    )
