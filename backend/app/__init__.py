import uuid
import structlog
from flask import Flask, g, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from .config import get_config
from .logging_config import configure_logging
from flask_cors import CORS

db = SQLAlchemy()
log = structlog.get_logger()

def create_app(config_override=None):
    configure_logging()

    app = Flask(__name__)
    app.config.from_object(config_override or get_config())

    # Initialize extensions
    db.init_app(app)
    CORS(app)

    # Request logging middleware
    @app.before_request
    def before_request():
        g.request_id = str(uuid.uuid4())
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            request_id=g.request_id,
            method=request.method,
            path=request.path,
        )
        log.info("request_started")

    @app.after_request
    def after_request(response):
        response.headers["X-Request-ID"] = g.get("request_id", "unknown")
        log.info("request_finished", status=response.status_code)
        return response

    # Error handlers
    from .domain.errors import DomainError

    @app.errorhandler(DomainError)
    def handle_domain_error(e):
        log.warning("domain_error", code=e.code, message=e.message)
        return jsonify({
            "data": None,
            "error": {"code": e.code, "message": e.message}
        }), e.status_code

    @app.errorhandler(422)
    def handle_validation_error(e):
        return jsonify({
            "data": None,
            "error": {"code": "VALIDATION_ERROR", "message": str(e)}
        }), 422

    @app.errorhandler(500)
    def handle_internal_error(e):
        log.error("internal_error", exc_info=True)
        return jsonify({
            "data": None,
            "error": {"code": "INTERNAL_ERROR", "message": "An unexpected error occurred"}
        }), 500

    # Register blueprints
    from .routes.health import health_bp
    from .routes.slots import slots_bp
    from .routes.bookings import bookings_bp
    from .routes.admin import admin_bp
    app.register_blueprint(health_bp, url_prefix="/api/v1")
    app.register_blueprint(slots_bp, url_prefix="/api/v1")
    app.register_blueprint(bookings_bp, url_prefix="/api/v1")
    app.register_blueprint(admin_bp, url_prefix="/api/v1")
    return app