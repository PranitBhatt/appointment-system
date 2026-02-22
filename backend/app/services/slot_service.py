import structlog
from datetime import datetime, timezone
from app import db
from app.repositories import SlotRepository
from app.schemas import SlotResponse, CreateSlotRequest, BulkCreateSlotRequest, BulkCreateSlotResponse
from app.domain.errors import DomainError, ErrorCode

log = structlog.get_logger()


class SlotService:

    def __init__(self, repo: SlotRepository = None):
        self.repo = repo or SlotRepository()

    def get_available_slots(self) -> list[SlotResponse]:
        slots = self.repo.get_all_available()
        return [SlotResponse.model_validate(s) for s in slots]

    def get_all_slots(self) -> list[SlotResponse]:
        """Admin view — returns all slots including booked ones."""
        slots = self.repo.get_all()
        return [SlotResponse.model_validate(s) for s in slots]

    def create_slot(self, request: CreateSlotRequest) -> SlotResponse:
        now = datetime.now(timezone.utc)
        if request.starts_at < now:
            raise DomainError(
                code=ErrorCode.VALIDATION_ERROR,
                message="Slot must be in the future",
                status_code=422
            )

        slot = self.repo.create(
            starts_at=request.starts_at,
            ends_at=request.ends_at
        )
        db.session.commit()
        log.info("slot_created", slot_id=slot.id)
        return SlotResponse.model_validate(slot)

    def bulk_create_slots(self, request: BulkCreateSlotRequest) -> BulkCreateSlotResponse:
        """
        Create multiple slots in one call. Partial success is allowed —
        if some slots fail validation, the valid ones are still created.
        This is a deliberate product decision: an operator setting up a week
        of slots should not lose all of them because one was misconfigured.
        """
        created_slots = []
        errors = []
        now = datetime.now(timezone.utc)

        for i, slot_req in enumerate(request.slots):
            try:
                if slot_req.starts_at < now:
                    raise ValueError("Slot must be in the future")

                slot = self.repo.create(
                    starts_at=slot_req.starts_at,
                    ends_at=slot_req.ends_at
                )
                created_slots.append(slot)

            except Exception as e:
                errors.append({
                    "index": i,
                    "starts_at": slot_req.starts_at.isoformat(),
                    "error": str(e)
                })

        if created_slots:
            db.session.commit()

        log.info(
            "bulk_slots_created",
            created=len(created_slots),
            failed=len(errors)
        )

        return BulkCreateSlotResponse(
            created=len(created_slots),
            slots=[SlotResponse.model_validate(s) for s in created_slots],
            errors=errors
        )

    def deactivate_slot(self, slot_id: str) -> SlotResponse:
        """Operator can deactivate a slot — removes it from public listing."""
        slot = self.repo.get_by_id(slot_id)
        if not slot:
            raise DomainError(
                code=ErrorCode.SLOT_NOT_FOUND,
                message=f"Slot {slot_id} not found",
                status_code=404
            )
        slot.is_active = False
        self.repo.save(slot)
        db.session.commit()
        log.info("slot_deactivated", slot_id=slot_id)
        return SlotResponse.model_validate(slot)

    def get_slot_by_id(self, slot_id: str) -> SlotResponse:
        slot = self.repo.get_by_id(slot_id)
        if not slot:
            raise DomainError(
                code=ErrorCode.SLOT_NOT_FOUND,
                message=f"Slot {slot_id} not found",
                status_code=404
            )
        return SlotResponse.model_validate(slot)