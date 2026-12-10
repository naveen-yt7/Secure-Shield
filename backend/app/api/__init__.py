from fastapi import APIRouter
from app.api.auth import router as auth_router
from app.api.uploads import router as uploads_router
from app.api.admin import router as admin_router
from app.api.demo import router as demo_router
from app.api.health import router as health_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(uploads_router)
api_router.include_router(admin_router)
api_router.include_router(demo_router)

__all__ = ["api_router"]

