from typing import Annotated

from fastapi import APIRouter, Query, status

from app.core.exceptions import NotFoundError
from app.schemas.room import RoomCreate, RoomResponse, RoomUpdate

# API Router
router = APIRouter(tags=["Rooms"])

rooms = [
    {
        "id": 1,
        "name": "Conference Room A",
        "location": "Library",
        "capacity": 10,
        "is_active": True,
    },
    {
        "id": 2,
        "name": "Conference Room B",
        "location": "ENG Bldg",
        "capacity": 100,
        "is_active": True,
    },
    {
        "id": 3,
        "name": "Conference Room C",
        "location": "Library",
        "capacity": 120,
        "is_active": True,
    },
]


# GET : All rooms
@router.get("/rooms", response_model=list[RoomResponse])
# can use "offset" - how many records to skip from start - often paired with limit
async def get_rooms(
    location: str | None = None,
    min_capacity: int | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
):
    result = rooms

    if location:
        result = [
            room for room in result if room["location"].lower() == location.lower()
        ]

    if min_capacity:
        result = [room for room in result if room["capacity"] >= min_capacity]

    return result[:limit]


# helper function
def get_room_or_404(room_id: int) -> dict:

    for room in rooms:
        if room["id"] == room_id:
            return room

    raise NotFoundError(f"ROOM {room_id} NOT FOUND")


# GET: Single room info
@router.get("/rooms/{room_id}", response_model=RoomResponse)
async def get_single_room(room_id: int):
    return get_room_or_404(
        room_id
    )  # makes call to helper function - to avoid code repeate


# PATCH: To update few changes
@router.patch("/rooms/{room_id}", response_model=RoomResponse)
async def patch_room(room_id: int, room_update: RoomUpdate):

    room = get_room_or_404(room_id)
    update_room = room_update.model_dump(exclude_unset=True, exclude_none=True)
    room.update(update_room)
    return room


# POST: Create a new room
@router.post("/rooms", status_code=status.HTTP_201_CREATED, response_model=RoomResponse)
async def create_room(new_room: RoomCreate):
    new_id = max((room["id"] for room in rooms), default=0) + 1
    room_dict = {"id": new_id, **new_room.model_dump(), "is_active": True}
    rooms.append(room_dict)
    return room_dict
