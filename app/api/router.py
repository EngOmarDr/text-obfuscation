from fastapi import APIRouter

from app.api.endpoints.meta import router as meta_router
from app.api.endpoints.obfuscate import router as obfuscate_router

api_router = APIRouter(prefix="/api")

api_router.include_router(meta_router)
api_router.include_router(obfuscate_router)
