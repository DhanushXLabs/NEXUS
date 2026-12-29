from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "AI Content & Code Analyzer API"
    DEBUG: bool = False

    # Comma-separated extra allowed origins, or "*" to allow any origin.
    # Local dev origins are always allowed.
    CORS_ORIGINS: str = ""
    # Serve frontend/dist from FastAPI (single-host deployment).
    SERVE_FRONTEND: bool = True

    MONGODB_URI: str
    MONGODB_DB_NAME: str = "ai_content_analyzer"

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.1-flash-lite"

    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = ""
    # Optional HTTPS relay for hosts that block outbound SMTP (e.g. Render free).
    SMTP_RELAY_URL: str = ""

    # Experimental target from synopsis section 16. Not a detector guarantee.
    AI_LIKELIHOOD_TARGET: int = 30

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


settings = Settings()

# Plain constants (not env-driven) so pydantic never tries to parse them.
MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB

TEXT_EXTENSIONS = {".txt", ".pdf", ".docx", ".md"}

LANGUAGE_EXTENSIONS = {
    "python": {".py"},
    "java": {".java"},
    "c": {".c", ".h"},
    "cpp": {".cpp", ".cc", ".cxx", ".hpp"},
    "javascript": {".js", ".jsx", ".ts", ".tsx"},
    "html": {".html", ".htm"},
    "css": {".css"},
    "sql": {".sql"},
}

ROLE_USER = "user"
ROLE_ADMIN = "admin"
