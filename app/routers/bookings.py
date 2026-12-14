from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.booking import BookingCreate, BookingResponse
from app.services.booking_service import (
    create_booking_service,
    get_all_bookings_service,
)

# API Router
router = APIRouter(tags=["Bookings"])


# Get: All bookings
@router.get("/bookings", response_model=list[BookingResponse])
def get_bookings(
    db: Session = Depends(get_db), limit: Annotated[int, Query(ge=1, le=100)] = 10
):
    return get_all_bookings_service(db, limit)


# Create a new Booking
@router.post(
    "/bookings", status_code=status.HTTP_201_CREATED, response_model=BookingResponse
)
def create_booking(new_booking: BookingCreate, db: Session = Depends(get_db)):
    return create_booking_service(new_booking, db)
