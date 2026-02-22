import uuid
from datetime import datetime, timezone
from app import db


def generate_uuid():
    return str(uuid.uuid4())


def utcnow():
    return datetime.now(timezone.utc)


class Slot(db.Model):
    __tablename__ = "slots"

    id         = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    starts_at  = db.Column(db.DateTime(timezone=True), nullable=False)
    ends_at    = db.Column(db.DateTime(timezone=True), nullable=False)
    is_active  = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    bookings = db.relationship("Booking", back_populates="slot", lazy="select")

    def __repr__(self):
        return f"<Slot {self.id} {self.starts_at}>"

    @property
    def is_available(self) -> bool:
        """A slot is available if it's active and has no confirmed booking."""
        return self.is_active and not any(
            b.status == "confirmed" for b in self.bookings
        )


class Booking(db.Model):
    __tablename__ = "bookings"

    id              = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    slot_id         = db.Column(db.String(36), db.ForeignKey("slots.id"), nullable=False)
    client_name     = db.Column(db.Text, nullable=False)
    client_email    = db.Column(db.Text, nullable=False)
    status          = db.Column(db.String(20), nullable=False, default="confirmed")
    confirm_token   = db.Column(db.Text, nullable=False, unique=True, default=generate_uuid)
    created_at      = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    slot = db.relationship("Slot", back_populates="bookings")

    VALID_STATUSES = {"confirmed", "cancelled"}

    def __repr__(self):
        return f"<Booking {self.id} {self.status}>"

    def cancel(self):
        """Enforce valid state transition. Raises ValueError on illegal transition."""
        if self.status == "cancelled":
            raise ValueError("Booking is already cancelled")
        self.status = "cancelled"


class AuditLog(db.Model):
    __tablename__ = "audit_log"

    id          = db.Column(db.Integer, primary_key=True, autoincrement=True)
    event       = db.Column(db.Text, nullable=False)
    entity_id   = db.Column(db.String(36), nullable=True)
    payload     = db.Column(db.JSON, nullable=True)
    occurred_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    def __repr__(self):
        return f"<AuditLog {self.event} {self.entity_id}>"