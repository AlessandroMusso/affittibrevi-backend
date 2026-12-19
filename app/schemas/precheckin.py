from datetime import date
from pydantic import BaseModel, Field

class GuestInput(BaseModel):
    first_name: str
    last_name: str
    sex: str
    date_of_birth: date
    place_of_birth: str | None = None
    citizenship: str | None = None
    document_type: str | None = None
    document_number: str | None = None
    document_issue_place: str | None = None
    role: str = "ospite"

class PreCheckinRequest(BaseModel):
    guests: list[GuestInput]

class GuestResult(BaseModel):
    guest_id: str
    alloggiati_web_ready: bool
    missing_fields: list[str]

class PreCheckinResponse(BaseModel):
    booking_id: str
    status: str
    guests: list[GuestResult]
