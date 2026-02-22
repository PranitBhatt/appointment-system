import structlog
from flask import Blueprint, jsonify, request
from pydantic import ValidationError
from app.services import BookingService
from app.schemas import CreateBookingRequest
from app.domain.errors import DomainError, ErrorCode

bookings_bp = Blueprint("bookings", __name__)
log = structlog.get_logger()


def success(data, status_code=200):
    return jsonify({"data": data, "error": None}), status_code


def error(code, message, status_code):
    return jsonify({"data": None, "error": {"code": code, "message": message}}), status_code


@bookings_bp.route("/bookings", methods=["POST"])
def create_booking():
    try:
        body = request.get_json(force=True) or {}
        req = CreateBookingRequest(**body)
    except ValidationError as e:
        return error(ErrorCode.VALIDATION_ERROR, e.errors(), 422)
    except Exception:
        return error(ErrorCode.VALIDATION_ERROR, "Invalid request body", 422)

    svc = BookingService()
    booking = svc.create_booking(req)
    return success(booking.model_dump(mode="json"), 201)


@bookings_bp.route("/bookings/<token>", methods=["GET"])
def get_booking(token):
    svc = BookingService()
    booking = svc.get_booking_by_token(token)
    return success(booking.model_dump(mode="json"))


@bookings_bp.route("/bookings/<token>", methods=["DELETE"])
def cancel_booking(token):
    svc = BookingService()
    booking = svc.cancel_booking(token)
    return success(booking.model_dump(mode="json"))

def get_all(self) -> list:
    """Admin view — all bookings ordered by creation date."""
    return db.session.query(Booking).order_by(Booking.created_at.desc()).all()