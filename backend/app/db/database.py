import logging

from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.errors import PyMongoError

from app.core.config import settings

logger = logging.getLogger(__name__)

client: MongoClient = MongoClient(
    settings.MONGODB_URI,
    serverSelectionTimeoutMS=8000,
    connectTimeoutMS=8000,
)

db = client[settings.MONGODB_DB_NAME]


def get_db():
    """Dependency that gives a route access to collections."""
    return db


def check_connection() -> bool:
    try:
        client.admin.command("ping")
        logger.info("MongoDB connection OK")
        return True
    except PyMongoError as exc:
        logger.error("MongoDB connection FAILED: %s", exc)
        return False


def close_connection() -> None:
    client.close()


def create_indexes() -> None:
    """Matches the collections listed in synopsis section 14."""
    db.users.create_index([("email", ASCENDING)], unique=True, name="uniq_email")
    db.users.create_index([("role", ASCENDING)], name="by_role")

    db.analyses.create_index(
        [("user_id", ASCENDING), ("created_at", DESCENDING)], name="by_user_date"
    )
    db.analysis_results.create_index([("analysis_id", ASCENDING)], name="by_analysis")
    db.rewritten_contents.create_index(
        [("analysis_id", ASCENDING)], name="by_analysis"
    )
    db.verification_tests.create_index([("analysis_id", ASCENDING)], name="by_analysis")
    db.verification_attempts.create_index(
        [("test_id", ASCENDING), ("user_id", ASCENDING)], name="by_test_user"
    )
    db.audit_logs.create_index(
        [("user_id", ASCENDING), ("timestamp", DESCENDING)], name="by_user_time"
    )
    db.audit_logs.create_index([("timestamp", DESCENDING)], name="by_time")
    db.password_resets.create_index(
        [("expires_at", ASCENDING)], expireAfterSeconds=0, name="ttl_expiry"
    )
    db.password_resets.create_index(
        [("email", ASCENDING), ("created_at", DESCENDING)], name="by_email_date"
    )
    logger.info("MongoDB indexes ensured")
