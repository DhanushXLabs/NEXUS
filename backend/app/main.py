import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.db.database import check_connection, close_connection, create_indexes
from app.routers import admin, analyze, auth, history, transform, verify

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

LOCAL_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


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

configured_origins = [
    origin.strip().rstrip("/")
    for origin in settings.CORS_ORIGINS.split(",")
    if origin.strip()
]
allow_all_origins = "*" in configured_origins
allowed_origins = (
    ["*"]
    if allow_all_origins
    else list(dict.fromkeys(LOCAL_ORIGINS + configured_origins))
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=None if allow_all_origins else r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=not allow_all_origins,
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
    from app.services.emailer import email_diagnostics

    return {
        "status": "ok",
        "database": "connected" if check_connection() else "disconnected",
        "app": settings.APP_NAME,
        "email": email_diagnostics(),
    }


SERVE_STATIC = settings.SERVE_FRONTEND and (FRONTEND_DIST / "index.html").is_file()


@app.get("/")
def root():
    if SERVE_STATIC:
        return FileResponse(FRONTEND_DIST / "index.html")
    return {
        "message": "AI Content & Code Analyzer API is running",
        "docs": "/docs",
        "health": "/api/health",
    }


# Serve the built React app when frontend/dist exists, with SPA fallback so
# client-side routes (e.g. /report/<id>) work on direct load or refresh.
if SERVE_STATIC:
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_frontend(full_path: str):
        if full_path.startswith(("api/", "docs", "redoc", "openapi.json")):
            raise HTTPException(status_code=404, detail="Not found")
        dist_root = FRONTEND_DIST.resolve()
        candidate = (dist_root / full_path).resolve()
        try:
            candidate.relative_to(dist_root)
        except ValueError:
            raise HTTPException(status_code=404, detail="Not found")
        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(dist_root / "index.html")
