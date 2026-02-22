from pydantic import BaseModel, model_validator
from datetime import datetime
from typing import Optional


class SlotResponse(BaseModel):
    id: str
    starts_at: datetime
    ends_at: datetime
    is_active: bool
    is_available: bool

    model_config = {"from_attributes": True}


class CreateSlotRequest(BaseModel):
    starts_at: datetime
    ends_at: datetime

    @model_validator(mode="after")
    def validate_times(self):
        if self.ends_at <= self.starts_at:
            raise ValueError("ends_at must be after starts_at")
        return self


class BulkCreateSlotRequest(BaseModel):
    slots: list[CreateSlotRequest]

    @model_validator(mode="after")
    def validate_bulk(self):
        if len(self.slots) == 0:
            raise ValueError("slots list cannot be empty")
        if len(self.slots) > 50:
            raise ValueError("Cannot create more than 50 slots at once")
        return self


class BulkCreateSlotResponse(BaseModel):
    created: int
    slots: list[SlotResponse]
    errors: list[dict]