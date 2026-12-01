from pydantic import BaseModel, ConfigDict, Field


class RoomBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=3)
    location: str = Field(min_length=3)
    capacity: int = Field(gt=0)  # capacity should be > 0
    description: str | None = None


class RoomCreate(RoomBase):
    pass


class RoomResponse(RoomBase):
    id: int
    is_active: bool
