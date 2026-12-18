from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.room import Room
from app.models.user import User
from app.schemas.room import RoomCreate, RoomUpdate
from app.services.audit_service import create_auditlog_service


# Helper function
def get_room_or_404(room_id: int, db: Session) -> Room:
    statement = select(Room).where(Room.id == room_id)
    room = db.execute(statement).scalar_one_or_none()
    if room is None:
        raise NotFoundError(f"Room {room_id} NOT FOUND")

    return room


# GET all rooms
def get_all_rooms_service(
    db: Session,
    location: str | None = None,
    min_capacity: int | None = None,
    limit: int = 10,
) -> list[Room]:

    statement = select(Room)
    if location is not None:
        statement = statement.where(Room.location.ilike(f"%{location}%"))

    if min_capacity is not None:
        statement = statement.where(Room.capacity >= min_capacity)

    statement = statement.order_by(Room.id).limit(limit)
    return db.scalars(statement).all()


# PATCH: Update few changes
def update_room_service(
    room_id: int, room_update: RoomUpdate, current_user: User, db: Session
) -> Room:

    room = get_room_or_404(room_id, db)
    changes = room_update.model_dump(exclude_unset=True, exclude_none=True)

    for field, value in changes.items():
        setattr(room, field, value)

    try:
        db.flush()
        create_auditlog_service(current_user, "room.updated", "room", room.id, db)
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise ConflictError(
            "Room name already exists. Please use unique room name"
        ) from e

    db.refresh(room)

    return room


# Create a New Room
def create_room_service(new_room: RoomCreate, current_user: User, db: Session) -> Room:

    data = new_room.model_dump()

    room = Room(**data)
    db.add(room)
    try:
        db.flush()
        create_auditlog_service(current_user, "room.created", "room", room.id, db)
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise ConflictError(
            "Room name already exists. Please use unique room name"
        ) from e

    db.refresh(room)

    return room
