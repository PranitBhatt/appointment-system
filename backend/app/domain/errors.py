from enum import Enum

class ErrorCode(str, Enum):
    SLOT_NOT_FOUND            = "SLOT_NOT_FOUND"
    SLOT_UNAVAILABLE          = "SLOT_UNAVAILABLE"
    BOOKING_NOT_FOUND         = "BOOKING_NOT_FOUND"
    BOOKING_ALREADY_CANCELLED = "BOOKING_ALREADY_CANCELLED"
    VALIDATION_ERROR          = "VALIDATION_ERROR"
    INTERNAL_ERROR            = "INTERNAL_ERROR"

class DomainError(Exception):
    def __init__(self, code: ErrorCode, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)