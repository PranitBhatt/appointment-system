from pydantic import BaseModel, EmailStr
from datetime import datetime


class BookingResponse(BaseModel):
    id: str
    slot_id: str
    client_name: str
    client_email: str
    status: str
    confirm_token: str
    created_at: datetime

    model_config = {"from_attributes": True}


class CreateBookingRequest(BaseModel):
    slot_id: str
    client_name: str
    client_email: EmailStr

    def validate_fields(self):
        if not self.client_name.strip():
            raise ValueError("client_name cannot be empty")
        if not self.slot_id.strip():
            raise ValueError("slot_id cannot be empty")