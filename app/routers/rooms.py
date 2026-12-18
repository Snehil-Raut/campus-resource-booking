from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.db.session import get_db
from app.models.user import User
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
def get_rooms(
    db: Session = Depends(get_db),
    location: str | None = None,
    min_capacity: int | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
):
    return get_all_rooms_service(db, location, min_capacity, limit)


# GET: Single room info
@router.get("/rooms/{room_id}", response_model=RoomResponse)
def get_single_room(room_id: int, db: Session = Depends(get_db)):
    return get_room_or_404(room_id, db)


# PATCH: To update few changes
@router.patch(
    "/rooms/{room_id}",
    response_model=RoomResponse,
)
def patch_room(
    room_id: int,
    room_update: RoomUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return update_room_service(room_id, room_update, current_user, db)


# POST: Create a new room
@router.post(
    "/rooms",
    status_code=status.HTTP_201_CREATED,
    response_model=RoomResponse,
)
def create_room(
    new_room: RoomCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return create_room_service(new_room, current_user, db)
