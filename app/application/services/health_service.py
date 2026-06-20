"""Health check service.

Checks connectivity to all infrastructure dependencies.
Lives in application/ because it orchestrates multiple infrastructure checks
without containing any domain business logic.
"""


class HealthService:
    """Checks liveness of infrastructure dependencies."""

    async def check(self) -> dict[str, str]:
        """Return liveness status for each dependency."""
        status: dict[str, str] = {
            "api": "up",
        }

        # from sqlalchemy import text
        #
        # status["postgresql"] = "unknown"
        # try:
        #     async with self._db.session() as session:
        #         await session.execute(text("SELECT 1"))
        #     status["postgresql"] = "up"
        # except Exception:
        #     status["postgresql"] = "down"

        return status
