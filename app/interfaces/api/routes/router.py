from fastapi import APIRouter

from app.interfaces.api.routes.base import root_router
from app.interfaces.api.routes.health import router as health_router
from app.interfaces.api.routes.interview import router as interview_router

# Create main router with version prefix
main_router = APIRouter(
    prefix="/api/v1",
)

# Include routers
main_router.include_router(health_router)
main_router.include_router(root_router)
main_router.include_router(interview_router)
