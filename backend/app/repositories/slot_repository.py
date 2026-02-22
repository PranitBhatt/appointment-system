import structlog
from typing import Optional
from app import db
from app.models import Slot

log = structlog.get_logger()


class SlotRepository:

    def get_all_available(self) -> list[Slot]:
        """Return all active slots. Availability checked via model property."""
        slots = db.session.query(Slot).filter(Slot.is_active == True).all()
        return [s for s in slots if s.is_available]

    def get_by_id(self, slot_id: str) -> Optional[Slot]:
        return db.session.query(Slot).filter(Slot.id == slot_id).first()

    def get_by_id_with_lock(self, slot_id: str) -> Optional[Slot]:
        """
        For SQLite: regular query (SQLite doesn't support SELECT FOR UPDATE).
        For PostgreSQL: swap the return line for:
            return db.session.query(Slot).filter(Slot.id == slot_id).with_for_update().first()
        """
        return db.session.query(Slot).filter(Slot.id == slot_id).first()

    def create(self, starts_at, ends_at) -> Slot:
        slot = Slot(starts_at=starts_at, ends_at=ends_at)
        db.session.add(slot)
        db.session.flush()   # get the ID without committing
        log.info("slot_created", slot_id=slot.id)
        return slot

    def save(self, slot: Slot) -> Slot:
        db.session.add(slot)
        return slot
    
    def get_all(self) -> list[Slot]:
        """Admin view — all slots regardless of availability."""
        return db.session.query(Slot).order_by(Slot.starts_at.asc()).all()