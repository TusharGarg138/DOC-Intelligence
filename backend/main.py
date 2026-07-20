"""FastAPI entry point - Document Intelligence Platform."""
import logging
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import ask, dashboard, summary, upload

load_dotenv()
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Doc Intelligence API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api")
app.include_router(ask.router, prefix="/api")
app.include_router(summary.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")


@app.on_event("startup")
async def startup() -> None:
    """Create local storage folders on startup."""
    for directory in ["uploads", "chroma_db", "metadata", "cache"]:
        os.makedirs(directory, exist_ok=True)


@app.get("/health", response_model=dict, summary="Health check")
def health() -> dict:
    """Return API health status."""
    return {"status": "ok"}

