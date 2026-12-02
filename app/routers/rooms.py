from fastapi import APIRouter

from app.schemas.room import RoomResponse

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


@router.get("/rooms", response_model=list[RoomResponse])
async def get_rooms():
    return rooms
