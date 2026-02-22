import structlog
from app import db
from app.repositories import SlotRepository, BookingRepository
from app.schemas import BookingResponse, CreateBookingRequest
from app.domain.errors import DomainError, ErrorCode

log = structlog.get_logger()


class BookingService:

    def __init__(self, slot_repo: SlotRepository = None, booking_repo: BookingRepository = None):
        self.slot_repo = slot_repo or SlotRepository()
        self.booking_repo = booking_repo or BookingRepository()

    def create_booking(self, request: CreateBookingRequest) -> BookingResponse:
        # Step 1: Lock the slot row for this transaction.
        # On PostgreSQL this becomes SELECT FOR UPDATE — prevents race conditions.
        # On SQLite this is a regular query (SQLite uses file-level locking).
        slot = self.slot_repo.get_by_id_with_lock(request.slot_id)

        if not slot:
            raise DomainError(
                code=ErrorCode.SLOT_NOT_FOUND,
                message=f"Slot {request.slot_id} not found",
                status_code=404
            )

        # Step 2: Check availability INSIDE the transaction.
        # This is the core invariant — no double booking.
        if not slot.is_available:
            raise DomainError(
                code=ErrorCode.SLOT_UNAVAILABLE,
                message="This slot is no longer available",
                status_code=409
            )

        # Step 3: Create the booking
        booking = self.booking_repo.create(
            slot_id=slot.id,
            client_name=request.client_name,
            client_email=request.client_email,
        )

        # Step 4: Audit log — every booking creation is recorded
        self.booking_repo.audit(
            event="booking_created",
            entity_id=booking.id,
            payload={
                "slot_id": slot.id,
                "client_email": request.client_email,
                "client_name": request.client_name,
            }
        )

        # Step 5: Commit everything atomically
        # If anything above failed, nothing is written to the DB
        db.session.commit()

        log.info("booking_confirmed", booking_id=booking.id, slot_id=slot.id)
        return BookingResponse.model_validate(booking)

    def get_booking_by_token(self, token: str) -> BookingResponse:
        booking = self.booking_repo.get_by_token(token)
        if not booking:
            raise DomainError(
                code=ErrorCode.BOOKING_NOT_FOUND,
                message="Booking not found",
                status_code=404
            )
        return BookingResponse.model_validate(booking)

    def cancel_booking(self, token: str) -> BookingResponse:
        booking = self.booking_repo.get_by_token(token)

        if not booking:
            raise DomainError(
                code=ErrorCode.BOOKING_NOT_FOUND,
                message="Booking not found",
                status_code=404
            )

        # State machine enforced on the model itself
        try:
            booking.cancel()
        except ValueError:
            raise DomainError(
                code=ErrorCode.BOOKING_ALREADY_CANCELLED,
                message="This booking has already been cancelled",
                status_code=409
            )

        # Audit log the cancellation
        self.booking_repo.audit(
            event="booking_cancelled",
            entity_id=booking.id,
            payload={"slot_id": booking.slot_id}
        )

        self.booking_repo.save(booking)
        db.session.commit()

        log.info("booking_cancelled", booking_id=booking.id)
        return BookingResponse.model_validate(booking)