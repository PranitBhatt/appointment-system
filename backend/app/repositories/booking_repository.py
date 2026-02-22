import structlog
from typing import Optional
from app import db
from app.models import Booking, AuditLog

log = structlog.get_logger()


class BookingRepository:

    def get_by_token(self, token: str) -> Optional[Booking]:
        return db.session.query(Booking).filter(Booking.confirm_token == token).first()

    def get_by_slot_id(self, slot_id: str) -> Optional[Booking]:
        """Get the confirmed booking for a slot, if one exists."""
        return (
            db.session.query(Booking)
            .filter(Booking.slot_id == slot_id, Booking.status == "confirmed")
            .first()
        )

    def create(self, slot_id: str, client_name: str, client_email: str) -> Booking:
        booking = Booking(
            slot_id=slot_id,
            client_name=client_name,
            client_email=client_email,
        )
        db.session.add(booking)
        db.session.flush()   # get the ID without committing
        log.info("booking_created", booking_id=booking.id, slot_id=slot_id)
        return booking

    def save(self, booking: Booking) -> Booking:
        db.session.add(booking)
        return booking

    def audit(self, event: str, entity_id: str, payload: dict):
        entry = AuditLog(event=event, entity_id=entity_id, payload=payload)
        db.session.add(entry)
    def get_all(self) -> list:
        """Admin view — all bookings ordered by creation date."""
        return db.session.query(Booking).order_by(Booking.created_at.desc()).all()