from fastapi import APIRouter, status

from app.schemas.room import RoomCreate, RoomResponse

# API Router
router = APIRouter(tags=["Rooms"])

rooms = [
    {
        "id": 1,
        "name": "Conference Room A",
        "location": "Library",
        "capacity": 10,
        "is_active": True,
    }
]


# GET : All rooms
@router.get("/rooms", response_model=list[RoomResponse])
async def get_rooms():
    return rooms


# POST: Create a new room
@router.post("/rooms", status_code=status.HTTP_201_CREATED, response_model=RoomResponse)
async def create_room(new_room: RoomCreate):
    new_id = max((room["id"] for room in rooms), default=0) + 1
    room_dict = {"id": new_id, **new_room.model_dump(), "is_active": True}
    rooms.append(room_dict)
    return room_dict
