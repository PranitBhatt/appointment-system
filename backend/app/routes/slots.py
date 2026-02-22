import structlog
from flask import Blueprint, jsonify, request
from pydantic import ValidationError
from app.services import SlotService
from app.schemas import CreateSlotRequest
from app.domain.errors import DomainError, ErrorCode

slots_bp = Blueprint("slots", __name__)
log = structlog.get_logger()


def success(data, status_code=200):
    return jsonify({"data": data, "error": None}), status_code


def error(code, message, status_code):
    return jsonify({"data": None, "error": {"code": code, "message": message}}), status_code


@slots_bp.route("/slots", methods=["GET"])
def list_slots():
    svc = SlotService()
    slots = svc.get_available_slots()
    return success([s.model_dump(mode="json") for s in slots])


@slots_bp.route("/slots/<slot_id>", methods=["GET"])
def get_slot(slot_id):
    svc = SlotService()
    slot = svc.get_slot_by_id(slot_id)
    return success(slot.model_dump(mode="json"))


@slots_bp.route("/slots", methods=["POST"])
def create_slot():
    try:
        body = request.get_json(force=True) or {}
        req = CreateSlotRequest(**body)
    except ValidationError as e:
        return error(ErrorCode.VALIDATION_ERROR, e.errors(), 422)
    except Exception:
        return error(ErrorCode.VALIDATION_ERROR, "Invalid request body", 422)

    svc = SlotService()
    slot = svc.create_slot(req)
    return success(slot.model_dump(mode="json"), 201)