from fastapi import APIRouter
from app.api.endpoints import auth, instagram, content, publishing, admin

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(instagram.router, prefix="/instagram", tags=["instagram"])
api_router.include_router(content.router, prefix="/content", tags=["content"])
api_router.include_router(publishing.router, prefix="/publishing", tags=["publishing"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])