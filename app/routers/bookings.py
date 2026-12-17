from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingResponse
from app.services.booking_service import (
    cancel_booking_service,
    create_booking_service,
    get_all_bookings_service,
    get_booking_or_404,
)

# API Router
router = APIRouter(tags=["Bookings"])


# Get: All bookings
@router.get("/bookings", response_model=list[BookingResponse])
def get_bookings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
):
    return get_all_bookings_service(current_user, db, limit)


# Get single bookings
@router.get("/bookings/{booking_id}", response_model=BookingResponse)
def get_single_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_booking_or_404(booking_id, current_user, db)


# Create a new Booking
@router.post(
    "/bookings",
    status_code=status.HTTP_201_CREATED,
    response_model=BookingResponse,
)
def create_booking(
    new_booking: BookingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return create_booking_service(new_booking, current_user, db)


# PATCH: Cancel booking
@router.patch("/bookings/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return cancel_booking_service(booking_id, current_user, db)
