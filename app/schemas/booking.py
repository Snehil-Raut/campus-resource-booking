from datetime import datetime
from enum import Enum

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class BookingStatus(str, Enum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class BookingBase(BaseModel):
    user_id: int = Field(gt=0)
    room_id: int = Field(gt=0)
    start_time: AwareDatetime
    end_time: AwareDatetime


class BookingCreate(BookingBase):
    @model_validator(mode="after")
    def validate_time_order(self) -> "BookingCreate":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class BookingResponse(BookingBase):
    id: int
    status: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
