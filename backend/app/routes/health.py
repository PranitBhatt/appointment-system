import structlog
from flask import Blueprint, jsonify
from .. import db

health_bp = Blueprint("health", __name__)
log = structlog.get_logger()

@health_bp.route("/health")
def health():
    try:
        db.session.execute(db.text("SELECT 1"))
        db_status = "ok"
    except Exception as e:
        log.error("health_check_db_failed", error=str(e))
        db_status = "unreachable"

    status = "ok" if db_status == "ok" else "degraded"
    http_code = 200 if status == "ok" else 503

    return jsonify({
        "data": {
            "status": status,
            "services": {"database": db_status}
        },
        "error": None
    }), http_code