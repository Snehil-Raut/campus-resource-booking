from app.core.exceptions import NotFoundError
from app.schemas.room import RoomCreate, RoomUpdate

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


# Helper function
def get_room_or_404(room_id: int) -> dict:

    for room in rooms:
        if room["id"] == room_id:
            return room

    raise NotFoundError(f"ROOM {room_id} NOT FOUND")


# GET all rooms
def get_all_rooms_service(
    location: str | None = None,
    min_capacity: int | None = None,
    limit: int = 10,
):

    result = rooms

    if location:
        result = [
            room for room in result if room["location"].lower() == location.lower()
        ]

    if min_capacity:
        result = [room for room in result if room["capacity"] >= min_capacity]

    return result[:limit]


# PATCH: Update few changes
def update_room_service(room_id: int, room_update: RoomUpdate):

    room = get_room_or_404(room_id)
    update_room = room_update.model_dump(exclude_unset=True, exclude_none=True)
    room.update(update_room)
    return room


# Create a New Room
def create_room_service(new_room: RoomCreate):
    new_id = max((room["id"] for room in rooms), default=0) + 1
    room_dict = {"id": new_id, **new_room.model_dump(), "is_active": True}
    rooms.append(room_dict)
    return room_dict
