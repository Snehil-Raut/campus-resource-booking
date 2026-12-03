from typing import Annotated

from fastapi import APIRouter, Query, status

from app.schemas.room import RoomCreate, RoomResponse, RoomUpdate
from app.services.room_service import (
    create_room_service,
    get_all_rooms_service,
    get_room_or_404,
    update_room_service,
)

# API Router
router = APIRouter(tags=["Rooms"])


# GET : All rooms
@router.get("/rooms", response_model=list[RoomResponse])
# can use "offset" - how many records to skip from start - often paired with limit
async def get_rooms(
    location: str | None = None,
    min_capacity: int | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
):
    return get_all_rooms_service(location, min_capacity, limit)


# GET: Single room info
@router.get("/rooms/{room_id}", response_model=RoomResponse)
async def get_single_room(room_id: int):
    return get_room_or_404(room_id)


# PATCH: To update few changes
@router.patch("/rooms/{room_id}", response_model=RoomResponse)
async def patch_room(room_id: int, room_update: RoomUpdate):
    return update_room_service(room_id, room_update)


# POST: Create a new room
@router.post("/rooms", status_code=status.HTTP_201_CREATED, response_model=RoomResponse)
async def create_room(new_room: RoomCreate):
    return create_room_service(new_room)
