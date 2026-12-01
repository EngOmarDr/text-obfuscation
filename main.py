from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router

app = FastAPI(
    title="Text Obfuscation API",
    description="API for detecting sensitive entities in text and documents (.docx, .txt, .pdf) and anonymizing them.",
    version="2.0.0",
)

app.include_router(api_router)

FRONTEND_DIST = Path(__file__).parent / "frontend" / "dist"
if FRONTEND_DIST.exists():
    app.mount(
        "/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend"
    )
