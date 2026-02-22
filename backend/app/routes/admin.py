import structlog
from flask import Blueprint, jsonify, request
from pydantic import ValidationError
from app.services import SlotService, BookingService
from app.schemas import CreateSlotRequest, BulkCreateSlotRequest
from app.domain.errors import ErrorCode

admin_bp = Blueprint("admin", __name__)
log = structlog.get_logger()


def success(data, status_code=200):
    return jsonify({"data": data, "error": None}), status_code


def error(code, message, status_code):
    return jsonify({"data": None, "error": {"code": code, "message": message}}), status_code


@admin_bp.route("/admin/slots", methods=["GET"])
def list_all_slots():
    """Admin view — all slots including booked ones."""
    svc = SlotService()
    slots = svc.get_all_slots()
    return success([s.model_dump(mode="json") for s in slots])


@admin_bp.route("/admin/slots", methods=["POST"])
def create_slot():
    try:
        body = request.get_json(force=True) or {}
        req = CreateSlotRequest(**body)
    except ValidationError as e:
        return error(ErrorCode.VALIDATION_ERROR, e.errors(), 422)

    svc = SlotService()
    slot = svc.create_slot(req)
    return success(slot.model_dump(mode="json"), 201)


@admin_bp.route("/admin/slots/bulk", methods=["POST"])
def bulk_create_slots():
    """
    Create multiple slots in one request.
    Accepts: { "slots": [{ "starts_at": "...", "ends_at": "..." }, ...] }
    Returns: { created: N, slots: [...], errors: [...] }
    Partial success is intentional — valid slots are created even if some fail.
    """
    try:
        body = request.get_json(force=True) or {}
        req = BulkCreateSlotRequest(**body)
    except ValidationError as e:
        return error(ErrorCode.VALIDATION_ERROR, e.errors(), 422)

    svc = SlotService()
    result = svc.bulk_create_slots(req)
    return success(result.model_dump(mode="json"), 201)


@admin_bp.route("/admin/slots/<slot_id>", methods=["DELETE"])
def deactivate_slot(slot_id):
    svc = SlotService()
    slot = svc.deactivate_slot(slot_id)
    return success(slot.model_dump(mode="json"))


@admin_bp.route("/admin/bookings", methods=["GET"])
def list_all_bookings():
    """Admin view — all bookings across all slots."""
    from app.repositories import BookingRepository
    from app.schemas import BookingResponse
    repo = BookingRepository()
    bookings = repo.get_all()
    return success([BookingResponse.model_validate(b).model_dump(mode="json") for b in bookings])