import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.database import check_connection, close_connection, create_indexes
from app.routers import admin, analyze, auth, history, transform, verify

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if check_connection():
        create_indexes()
    else:
        logger.error("Starting without a working MongoDB connection.")
    yield
    close_connection()


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Analysis, transformation and knowledge verification for text and code.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(analyze.router)
app.include_router(transform.router)
app.include_router(verify.router)
app.include_router(history.router)
app.include_router(admin.router)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "database": "connected" if check_connection() else "disconnected",
        "app": settings.APP_NAME,
    }


@app.get("/")
def root():
    return {
        "message": "AI Content & Code Analyzer API is running",
        "docs": "/docs",
        "health": "/api/health",
    }
